from collections import defaultdict, deque

import pandas as pd

from prepare.constants import (
    CATEGORY_COLUMNS,
    COL_BRAND,
    COL_COMPANY,
    COL_DRIVE_TYPE,
    COL_ENGINE_VOLUME,
    COL_FUEL_TYPE,
    COL_MANUFACTURE_YEAR,
    COL_MANUFACTURER_COUNTRY,
    COL_MODEL,
    COL_MONTH,
    COL_OBLAST,
    COL_PRICE_USD,
    COL_QUANTITY,
    COL_REGION,
    COL_SALE_DATE,
    COL_SALE_USD,
    COL_TRANSMISSION,
    COL_YEAR,
    COMPANY_ALIASES,
    COUNTRY_TO_ALPHA3,
    DRIVE_TYPE_TO_CODE,
    FUEL_TYPE_TO_CODE,
    INVALID_ENGINE_VOLUME_MARKERS,
    MONTH_TO_NUMBER,
    TRANSMISSION_TO_TYPE,
    UNUSED_COLUMNS,
)


def _as_text(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip()


def _looks_like_engine_volume(series: pd.Series) -> pd.Series:
    return _as_text(series).str.match(r"^\d+([.,]\d+)?$", na=False)


def _looks_like_transmission(series: pd.Series) -> pd.Series:
    normalized = _as_text(series).str.lower().str.replace(" ", "", regex=False)
    return normalized.isin(TRANSMISSION_TO_TYPE)


def _looks_like_drive(series: pd.Series) -> pd.Series:
    normalized = _as_text(series).str.lower().str.replace(" ", "", regex=False)
    return normalized.isin(DRIVE_TYPE_TO_CODE)


def report_unknown_values(values: pd.Series, mapping: dict, label: str) -> None:
    unknown = {value for value in values.unique() if pd.notna(value)} - set(mapping)
    if unknown:
        print(f"Неизвестные {label}: {sorted(unknown, key=str)}")


def drop_unused_columns(data: pd.DataFrame) -> pd.DataFrame:
    """Удаляет столбцы без аналитической ценности или с критичной долей пропусков."""
    data = data.copy()
    existing = [col for col in UNUSED_COLUMNS if col in data.columns]
    return data.drop(columns=existing)


def repair_shifted_vehicle_fields(data: pd.DataFrame) -> pd.DataFrame:
    """Возвращает на место поля, съехавшие в соседние столбцы.

    В части строк Renault объём двигателя записан в топливо, коробка — в объём,
    а тип привода — в коробку. Такие значения восстанавливаем до кодирования справочников.
    """
    data = data.copy()
    fuel = data[COL_FUEL_TYPE]
    engine = data[COL_ENGINE_VOLUME]
    transmission = data[COL_TRANSMISSION]

    fuel_is_volume = _looks_like_engine_volume(fuel)
    engine_is_transmission = _looks_like_transmission(engine)
    engine_is_zero = _as_text(engine).isin(["0", "0.0", "0,0"])
    shifted = fuel_is_volume & (engine_is_transmission | engine_is_zero)

    data.loc[shifted, COL_ENGINE_VOLUME] = fuel[shifted]
    data.loc[shifted, COL_FUEL_TYPE] = pd.NA

    recovered_transmission = shifted & engine_is_transmission
    data.loc[recovered_transmission, COL_TRANSMISSION] = engine[recovered_transmission]

    recovered_drive = recovered_transmission & _looks_like_drive(transmission)
    data.loc[recovered_drive, COL_DRIVE_TYPE] = transmission[recovered_drive]

    unknown_technical = shifted & _as_text(transmission).isin(["0", "0.0"])
    data.loc[unknown_technical, [COL_TRANSMISSION, COL_DRIVE_TYPE]] = pd.NA

    leftover_zero_drive = _as_text(data[COL_DRIVE_TYPE]).isin(["0", "0.0"])
    data.loc[leftover_zero_drive, COL_DRIVE_TYPE] = pd.NA

    print(f"Этап secondary: восстановлено строк со сдвигом полей — {int(shifted.sum())}")
    return data


def to_numeric_fields(data: pd.DataFrame) -> pd.DataFrame:
    """Приводит количество, цены и год выпуска к числовому типу."""
    data = data.copy()
    cols = [COL_QUANTITY, COL_PRICE_USD, COL_SALE_USD, COL_MANUFACTURE_YEAR]
    data[cols] = (
        data[cols]
        .astype(str)
        .apply(
            lambda s: s.str.replace("\u00a0", "", regex=False)
            .str.replace(r"\s+", "", regex=True)
            .str.replace(",", ".", regex=False)
        )
        .apply(pd.to_numeric, errors="coerce")
    )
    return data


def to_country_code(data: pd.DataFrame) -> pd.DataFrame:
    report_unknown_values(data[COL_MANUFACTURER_COUNTRY], COUNTRY_TO_ALPHA3, "страны")

    data = data.copy()
    data[COL_MANUFACTURER_COUNTRY] = data[COL_MANUFACTURER_COUNTRY].map(COUNTRY_TO_ALPHA3)
    return data


def to_fuel_type(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    normalized = data[COL_FUEL_TYPE].str.strip().str.lower()
    report_unknown_values(normalized, FUEL_TYPE_TO_CODE, "виды топлива")

    data[COL_FUEL_TYPE] = normalized.map(FUEL_TYPE_TO_CODE).fillna("NA")
    return data


def to_drive_type(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    normalized = data[COL_DRIVE_TYPE].str.strip().str.lower().str.replace(" ", "", regex=False)
    report_unknown_values(normalized, DRIVE_TYPE_TO_CODE, "типы привода")

    data[COL_DRIVE_TYPE] = normalized.map(DRIVE_TYPE_TO_CODE).fillna("NA")
    return data


def to_sale_date(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    report_unknown_values(data[COL_MONTH], MONTH_TO_NUMBER, "месяцы")

    months = data[COL_MONTH].map(MONTH_TO_NUMBER)
    data[COL_SALE_DATE] = (
        pd.to_datetime({"year": data[COL_YEAR], "month": months, "day": 1})
        + pd.offsets.MonthEnd(0)
    )
    data = data.drop(columns=[COL_YEAR, COL_MONTH])
    return data


def to_company(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    normalized = data[COL_COMPANY].str.strip()
    remapped = normalized.str.lower().map(COMPANY_ALIASES)
    data[COL_COMPANY] = remapped.fillna(normalized)
    return data


def to_engine_volume(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    raw = data[COL_ENGINE_VOLUME].astype(str).str.strip()

    # Мощность в л.с. и запас хода в kWh — не объём двигателя.
    raw_lower = raw.str.casefold()
    not_volume_mask = pd.concat(
        [raw_lower.str.contains(marker, regex=False, na=False) for marker in INVALID_ENGINE_VOLUME_MARKERS],
        axis=1,
    ).any(axis=1)

    cleaned = (
        raw.str.replace(",", ".", regex=False)
        .str.replace(r"[Ll]", "", regex=True)
        .str.strip(" .")
    )
    volume = pd.to_numeric(
        cleaned.str.extract(r"(\d+(?:\.\d+)?)", expand=False),
        errors="coerce",
    )
    volume = volume.mask(not_volume_mask)

    # Chevrolet Niva: корректны только 1.7 и 1.8, остальные значения — сбитый разряд.
    niva_mask = (
        data[COL_BRAND].eq("Chevrolet")
        & data[COL_MODEL].eq("Niva")
        & ~volume.isin([1.7, 1.8])
    )
    volume = volume.mask(niva_mask, 1.7)
    # Нулевой объём — неизвестное значение, а не характеристика двигателя.
    volume = volume.mask(volume <= 0)

    data[COL_ENGINE_VOLUME] = volume
    return data


def to_region_and_oblast(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    for col in (COL_REGION, COL_OBLAST):
        data[col] = (
            data[col]
            .str.strip()
            .str.title()
            .str.replace(r"\bГ\.", "г.", regex=True)
        )
    return data


def to_transmission(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    normalized = (
        data[COL_TRANSMISSION]
        .str.strip()
        .str.lower()
        .str.replace(" ", "", regex=False)
    )
    unknown = sorted(
        {value for value in normalized.unique() if pd.notna(value)}
        - set(TRANSMISSION_TO_TYPE),
        key=str,
    )
    if unknown:
        raise ValueError(f"Необработанные значения типа трансмиссии: {unknown}")

    data[COL_TRANSMISSION] = normalized.map(TRANSMISSION_TO_TYPE).fillna("NA")
    return data


def drop_invalid_sales(data: pd.DataFrame) -> pd.DataFrame:
    """Удаляет сделки без количества или с нулевой суммой продажи."""
    data = data.copy()
    invalid = data[COL_QUANTITY].isna() | (data[COL_QUANTITY] <= 0) | (data[COL_SALE_USD] <= 0)
    print(f"Этап secondary: удалено некорректных сделок — {int(invalid.sum())}")
    return data.loc[~invalid].copy()


def to_final_types(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    data[COL_SALE_DATE] = pd.to_datetime(data[COL_SALE_DATE])
    data[COL_QUANTITY] = data[COL_QUANTITY].astype("int64")
    data[COL_MANUFACTURE_YEAR] = data[COL_MANUFACTURE_YEAR].astype("Int64")
    data[CATEGORY_COLUMNS] = data[CATEGORY_COLUMNS].astype("category")
    return data


# Удаляет возвраты и продажи, по которым они оформлены.
def remove_returns(data: pd.DataFrame) -> pd.DataFrame:
    numeric_cols = [COL_QUANTITY, COL_PRICE_USD, COL_SALE_USD]
    is_return = (data[numeric_cols] < 0).any(axis=1)
    assert isinstance(is_return, pd.Series)

    returns = data[is_return]
    if returns.empty:
        print("Этап secondary: возвратов не найдено")
        return data.copy()

    excluded_cols = {
        COL_QUANTITY,
        COL_PRICE_USD,
        COL_SALE_USD,
        COL_YEAR,
        COL_MONTH,
        COL_SALE_DATE,
    }
    match_cols = [col for col in data.columns if col not in excluded_cols]

    def make_key(row_values: tuple) -> tuple:
        return tuple(None if pd.isna(v) else v for v in row_values)

    candidates = data[~is_return]
    candidates_by_key: dict[tuple, deque] = defaultdict(deque)
    for idx, values in zip(candidates.index, candidates[match_cols].itertuples(index=False, name=None)):
        candidates_by_key[make_key(values)].append(idx)

    indices_to_drop = []
    for return_idx, values in zip(returns.index, returns[match_cols].itertuples(index=False, name=None)):
        matching_indices = candidates_by_key.get(make_key(values))
        if matching_indices:
            sale_idx = matching_indices.popleft()
            indices_to_drop.extend((return_idx, sale_idx))

    matched_pairs = len(indices_to_drop) // 2
    unmatched_returns = len(returns) - matched_pairs
    print(
        f"Этап secondary: удалено пар возврат/продажа — {matched_pairs}, "
        f"несопоставленных возвратов — {unmatched_returns}"
    )
    return data.drop(index=indices_to_drop)
