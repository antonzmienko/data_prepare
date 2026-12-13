from pathlib import Path

import pandas as pd

DATASET_PATH = Path(__file__).resolve().parents[2] / "datasets" / "autokz2019.csv"


def main() -> None:
    df = pd.read_csv(DATASET_PATH, sep=";", decimal=",")

    print(f"Файл: {DATASET_PATH}")
    print(f"Строк: {len(df)}, столбцов: {len(df.columns)}")
    print("\nСтолбцы:")
    print(df.columns.tolist())
    print("\nПервые строки:")
    print(df.head())
    print("\nИнформация:")
    df.info()
    print("\nОписание числовых столбцов:")
    print(df.describe())
