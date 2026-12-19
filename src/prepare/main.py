import argparse

import pandas as pd

from prepare.constants import (
    COLUMN_RENAME,
    CSV_DECIMAL,
    CSV_SEP,
    DATASET_PATH,
    DATASETS_DIR,
    OUTPUT_FILENAME_STEP1,
    OUTPUT_FILENAME_STEP2,
    PRIMARY_STEP_NAME,
    REQUIRED_COLUMNS,
    SECONDARY_STEP_NAME,
)
from prepare.helpers import (
    drop_invalid_sales,
    drop_unused_columns,
    remove_returns,
    repair_shifted_vehicle_fields,
    to_company,
    to_country_code,
    to_drive_type,
    to_engine_volume,
    to_final_types,
    to_fuel_type,
    to_numeric_fields,
    to_region_and_oblast,
    to_sale_date,
    to_transmission,
)


def primary_prepare() -> str:
    data = pd.read_csv(DATASET_PATH, sep=CSV_SEP, decimal=CSV_DECIMAL)

    data = data[REQUIRED_COLUMNS]
    data = data.rename(columns=COLUMN_RENAME)

    object_columns = data.select_dtypes(include=["object", "string"]).columns
    data[object_columns] = data[object_columns].replace(r"^\s*$", pd.NA, regex=True)
    empty_rows = data.isna().all(axis=1).sum()
    print(f"Этап {PRIMARY_STEP_NAME}: пустых строк — {empty_rows}")
    data = data.dropna(how="all")

    # Дубликаты ищем до удаления столбцов, иначе разные сделки могут схлопнуться.
    duplicates = int(data.duplicated().sum())
    print(f"Этап {PRIMARY_STEP_NAME}: дубликатов — {duplicates}")
    data = data.drop_duplicates()
    data = drop_unused_columns(data)

    output_path = DATASETS_DIR / OUTPUT_FILENAME_STEP1
    data.to_csv(path_or_buf=output_path, sep=CSV_SEP, index=False)
    print(f"Этап {PRIMARY_STEP_NAME}: файл сохранён в {output_path}")
    return output_path


def secondary_prepare(path) -> str:
    data = pd.read_csv(
        path,
        sep=CSV_SEP,
        decimal=CSV_DECIMAL,
        keep_default_na=False,
        na_values=[""],
    )
    data = drop_unused_columns(data)
    data = repair_shifted_vehicle_fields(data)
    data = to_country_code(data)
    data = to_fuel_type(data)
    data = to_drive_type(data)
    data = to_numeric_fields(data)
    data = to_engine_volume(data)
    data = to_region_and_oblast(data)
    data = to_sale_date(data)
    data = to_company(data)
    data = to_transmission(data)
    data = remove_returns(data)
    data = drop_invalid_sales(data)
    data = to_final_types(data)

    output_path = DATASETS_DIR / OUTPUT_FILENAME_STEP2
    data.to_csv(path_or_buf=output_path, sep=CSV_SEP, index=False)
    print(f"Этап {SECONDARY_STEP_NAME}: файл сохранён в {output_path}")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Подготовка датасета продаж автомобилей")
    parser.add_argument(
        "--step",
        "-s",
        type=str,
        default="full",
        help="Этап подготовки: primary, secondary или full",
    )
    parser.add_argument(
        "--path",
        "-p",
        type=str,
        default=None,
        help="Путь к файлу для этапа secondary",
    )
    args = parser.parse_args()

    if args.step == "primary":
        primary_prepare()
        return
    if args.step == "secondary":
        path = args.path or (DATASETS_DIR / OUTPUT_FILENAME_STEP1)
        secondary_prepare(path)
        return
    if args.step == "full":
        step1_path = primary_prepare()
        secondary_prepare(step1_path)
        return

    print(f"Этап {args.step} не найден")
