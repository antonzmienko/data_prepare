import pandas as pd
import argparse

from prepare.constants import (
    DATASET_PATH,
    DATASETS_DIR,
    OUTPUT_FILENAME_STEP1,
    OUTPUT_FILENAME_STEP2,
    REQUIRED_COLUMNS,
    COLUMN_RENAME,
    PRIMARY_STEP_NAME,
    COL_QUANTITY,
    COL_PRICE_USD,
    COL_SALE_USD,
    COL_MANUFACTURE_YEAR,
)
from prepare.helpers import (
    to_country_code,
    to_fuel_type,
    to_drive_type,
    to_engine_volume,
    to_region_and_oblast,
    to_sale_date,
    to_company,
    to_transmission,
    to_final_types,
    remove_returns,
)


def primary_prepare():
    data = pd.read_csv(DATASET_PATH, sep=";")

    # оставляем только нужные столбцы
    data = data[REQUIRED_COLUMNS]

    # переименование столбцов на латиницу
    data = data.rename(columns=COLUMN_RENAME)

    # удаляем пустые строки
    object_columns = data.select_dtypes(include=["object", "string"]).columns
    data[object_columns] = data[object_columns].replace(r"^\s*$", pd.NA, regex=True)
    empty_rows = data.isna().all(axis=1).sum()
    print(f"Этап {PRIMARY_STEP_NAME}: Пустых строк - {empty_rows}")
    data = data.dropna(how="all")

    # удаляем дубликаты
    print(f"Этап {PRIMARY_STEP_NAME}: Дубликатов - {data.duplicated().sum()}")
    data = data.drop_duplicates()

    # сохранение в csv
    output_path = DATASETS_DIR / OUTPUT_FILENAME_STEP1
    data.to_csv(path_or_buf=output_path, sep=";", index=False)

    print(f"Этап {PRIMARY_STEP_NAME}: Файл подготовлен и сохранен в ", output_path)

    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Подготовка датасета")
    parser.add_argument(
        "--step",
        "-s",
        type=str,
        default=None,
        help="Этап подготовки датасета",
    )
    parser.add_argument(
        "--path",
        "-p",
        type=str,
        default=None,
        help="Путь к файлу",
    )

    args = parser.parse_args()
    step = args.step
    path = args.path

    if step == "primary":
        file_path = primary_prepare()
        return
    if step == "secondary":
        if path is None:
            print("Укажите путь к файлу")
            return
        data = pd.read_csv(path, sep=";")
        data = to_country_code(data)
        data = to_fuel_type(data)
        data = to_drive_type(data)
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

        data = to_engine_volume(data)
        data = to_region_and_oblast(data)
        data = to_sale_date(data)
        data = to_company(data)
        data = to_transmission(data)
        data = remove_returns(data)
        data = to_final_types(data)

        output_path = DATASETS_DIR / OUTPUT_FILENAME_STEP2
        data.to_csv(path_or_buf=output_path, sep=";", index=False)
        print(f"Этап secondary: Файл подготовлен и сохранен в ", output_path)
        return
    else:
        print(f"Этап {step} не найден")
        return
