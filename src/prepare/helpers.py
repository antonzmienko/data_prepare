from collections import defaultdict, deque

import pandas as pd

from prepare.constants import (
    COL_YEAR,
    COL_MONTH,
    COL_SALE_DATE,
    COL_COMPANY,
    COL_BRAND,
    COL_MODEL,
    COL_MANUFACTURER_COUNTRY,
    COL_FUEL_TYPE,
    COL_ENGINE_VOLUME,
    COL_TRANSMISSION,
    COL_DRIVE_TYPE,
    COL_REGION,
    COL_OBLAST,
    COL_QUANTITY,
    COL_PRICE_USD,
    COL_SALE_USD,
    COUNTRY_TO_ALPHA3,
    FUEL_TYPE_TO_CODE,
    DRIVE_TYPE_TO_CODE,
    TRANSMISSION_TO_TYPE,
    MONTH_TO_NUMBER,
    COMPANY_ALIASES,
    INVALID_ENGINE_VOLUME_MARKERS,
    CATEGORY_COLUMNS,
)


def report_unknown_values(values: pd.Series, mapping: dict, label: str) -> None:
    unknown = {value for value in values.unique() if pd.notna(value)} - set(mapping)
    if unknown:
        print(f"Неизвестные {label}: {sorted(unknown, key=str)}")


def to_country_code(data: pd.DataFrame) -> pd.DataFrame:
    report_unknown_values(data[COL_MANUFACTURER_COUNTRY], COUNTRY_TO_ALPHA3, "страны")

    data = data.copy()
    data[COL_MANUFACTURER_COUNTRY] = data[COL_MANUFACTURER_COUNTRY].map(COUNTRY_TO_ALPHA3)
    return data


def to_fuel_type(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    normalized = data[COL_FUEL_TYPE].str.strip().str.lower()
    report_unknown_values(normalized, FUEL_TYPE_TO_CODE, "виды топлива")

    data[COL_FUEL_TYPE] = normalized.map(FUEL_TYPE_TO_CODE)
    return data


def to_drive_type(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    normalized = data[COL_DRIVE_TYPE].str.strip().str.lower().str.replace(" ", "", regex=False)
    report_unknown_values(normalized, DRIVE_TYPE_TO_CODE, "типы привода")

    data[COL_DRIVE_TYPE] = normalized.map(DRIVE_TYPE_TO_CODE)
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

    # для всех значений, не относящихся к объему двигателя ставим 0
    raw_lower = raw.str.casefold()
    not_volume_mask = pd.concat(
        [raw_lower.str.contains(marker, regex=False, na=False) for marker in INVALID_ENGINE_VOLUME_MARKERS],
        axis=1,
    ).any(axis=1)

    # оставляем только float
    cleaned = (
        raw.str.replace(",", ".", regex=False)
        .str.replace(r"[Ll]", "", regex=True)
        .str.strip(" .")
    )
    volume = pd.to_numeric(
        cleaned.str.extract(r"(\d+(?:\.\d+)?)", expand=False),
        errors="coerce",
    )
    volume = volume.mask(not_volume_mask, 0)

    # обработка Chevrolet Niva: допустимы 1.7 и 1.8, остальное -> 1.7
    niva_mask = (
        data[COL_BRAND].eq("Chevrolet")
        & data[COL_MODEL].eq("Niva")
        & ~volume.isin([1.7, 1.8])
    )
    volume = volume.mask(niva_mask, 1.7)
    volume = volume.fillna(0)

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


def to_final_types(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    data[COL_SALE_DATE] = pd.to_datetime(data[COL_SALE_DATE])
    data[CATEGORY_COLUMNS] = data[CATEGORY_COLUMNS].astype("category")
    return data

#Удаляет возвраты и покупки по ним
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
