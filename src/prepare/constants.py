from pathlib import Path

DATASET_PATH = Path(__file__).resolve().parents[2] / "datasets" / "autokz2019.csv"
DATASETS_DIR = DATASET_PATH.parent
OUTPUT_FILENAME_STEP1 = "step1.csv"
OUTPUT_FILENAME_STEP2 = "step2.csv"
CSV_SEP = ";"
CSV_DECIMAL = ","

COL_YEAR = "year"
COL_MONTH = "month"
COL_SALE_DATE = "sale_date"
COL_COMPANY = "company"
COL_BRAND = "brand"
COL_MODEL = "model"
COL_MODIFICATION = "modification"
COL_MANUFACTURE_YEAR = "manufacture_year"
COL_MANUFACTURER_COUNTRY = "manufacturer_country"
COL_FUEL_TYPE = "fuel_type"
COL_ENGINE_VOLUME = "engine_volume"
COL_TRANSMISSION = "transmission"
COL_DRIVE_TYPE = "drive_type"
COL_SEGMENT = "segment"
COL_REGION = "region"
COL_DEALER_NAME = "dealer_name"
COL_CLIENT_TYPE = "client_type"
COL_PAYMENT_FORM = "payment_form"
COL_QUANTITY = "quantity"
COL_PRICE_USD = "price_usd"
COL_SALE_USD = "sale_usd"
COL_OBLAST = "oblast"
COL_SEGMENTATION_2013 = "segmentation_2013"
COL_CLASS_2013 = "class_2013"
COL_SEGMENTATION_ENG = "segmentation_eng"
COL_PRODUCTION_LOCALIZATION = "production_localization"

COLUMN_RENAME = {
    "Год": COL_YEAR,
    "Месяц": COL_MONTH,
    "Компания": COL_COMPANY,
    "Бренд": COL_BRAND,
    "Модель": COL_MODEL,
    "Модификация": COL_MODIFICATION,
    "Год выпуска": COL_MANUFACTURE_YEAR,
    "Страна-производитель": COL_MANUFACTURER_COUNTRY,
    "Вид топлива": COL_FUEL_TYPE,
    "Объём двиг, л,": COL_ENGINE_VOLUME,
    "Коробка передач": COL_TRANSMISSION,
    "Тип привода": COL_DRIVE_TYPE,
    "Сегмент": COL_SEGMENT,
    "Регион": COL_REGION,
    "Наименование дилерского центра": COL_DEALER_NAME,
    "Тип клиента": COL_CLIENT_TYPE,
    "Форма расчета": COL_PAYMENT_FORM,
    "Количество": COL_QUANTITY,
    "Цена, USD": COL_PRICE_USD,
    "Продажа, USD": COL_SALE_USD,
    "Область": COL_OBLAST,
    "Сегментация 2013": COL_SEGMENTATION_2013,
    "Класс 2013": COL_CLASS_2013,
    "Сегментация Eng": COL_SEGMENTATION_ENG,
    "Локализация производства": COL_PRODUCTION_LOCALIZATION,
}

REQUIRED_COLUMNS = list(COLUMN_RENAME.keys())

UNUSED_COLUMNS = [
    COL_MODIFICATION,
    COL_SEGMENT,
    COL_DEALER_NAME,
    COL_CLIENT_TYPE,
    COL_PAYMENT_FORM,
    COL_SEGMENTATION_ENG,
    COL_PRODUCTION_LOCALIZATION,
]

PRIMARY_STEP_NAME = "primary"
SECONDARY_STEP_NAME = "secondary"

COUNTRY_TO_ALPHA3 = {
    "Германия": "DEU",
    "Республика Казахстан": "KAZ",
    "США": "USA",
    "Российская Федерация": "RUS",
    "Корея": "KOR",
    "UK": "GBR",
    "Япония": "JPN",
    "Польша": "POL",
    "Швеция": "SWE",
    "Белоруссия": "BLR",
    "Китай": "CHN",
    "Бельгия": "BEL",
    "Австрия": "AUT",
    "Нидерланды": "NLD",
    "Испания": "ESP",
    "Таиланд": "THA",
    "Узбекистан": "UZB",
    "Венгрия": "HUN",
    "Турция": "TUR",
}

FUEL_TYPE_TO_CODE = {
    "бензин": "F",
    "дизель": "D",
    "электро": "E",
    "электричество": "E",
    "гибрид": "HYB",
    "0": "NA",
    "1,6": "NA",
    "2": "NA",
    None: "NA",
}

DRIVE_TYPE_TO_CODE = {
    "передний": "FWD",
    "fwd": "FWD",
    "передний(ff)": "FWD",
    "ff": "FWD",
    "4wd": "4WD",
    "awd": "4WD",
    "полный": "4WD",
    "quattro": "4WD",
    "4motion": "4WD",
    "4x4": "4WD",
    "4х4": "4WD",
    "2wd": "2WD",
    "4х2.2": "2WD",
    "4x2": "2WD",
    "4х2": "2WD",
    "rwd": "RWD",
    "задний": "RWD",
    "#н/д": "NA",
    "0": "NA",
    "астана": "NA",
}

TRANSMISSION_AUTO = "Автомат"
TRANSMISSION_MANUAL = "Механика"

TRANSMISSION_TO_TYPE = {
    # Автомат (АКПП, вариатор, робот, редуктор)
    "at": TRANSMISSION_AUTO,
    "ат": TRANSMISSION_AUTO,
    "аt": TRANSMISSION_AUTO,
    "a/t": TRANSMISSION_AUTO,
    "а/t": TRANSMISSION_AUTO,
    "акп": TRANSMISSION_AUTO,
    "акпп": TRANSMISSION_AUTO,
    "4at": TRANSMISSION_AUTO,
    "4ат": TRANSMISSION_AUTO,
    "5at": TRANSMISSION_AUTO,
    "5ат": TRANSMISSION_AUTO,
    "6at": TRANSMISSION_AUTO,
    "6ат": TRANSMISSION_AUTO,
    "6a": TRANSMISSION_AUTO,
    "6а": TRANSMISSION_AUTO,
    "7at": TRANSMISSION_AUTO,
    "7ат": TRANSMISSION_AUTO,
    "7акп": TRANSMISSION_AUTO,
    "8": TRANSMISSION_AUTO,
    "8a": TRANSMISSION_AUTO,
    "8at": TRANSMISSION_AUTO,
    "8ат": TRANSMISSION_AUTO,
    "8акпп": TRANSMISSION_AUTO,
    "8-ступакпп": TRANSMISSION_AUTO,
    "8акппtiptronics": TRANSMISSION_AUTO,
    "9at": TRANSMISSION_AUTO,
    "12at": TRANSMISSION_AUTO,
    "12ат": TRANSMISSION_AUTO,
    "s-tronic": TRANSMISSION_AUTO,
    "tiptronic": TRANSMISSION_AUTO,
    "steptronic": TRANSMISSION_AUTO,
    "7g-tronic": TRANSMISSION_AUTO,
    "9g-tronic": TRANSMISSION_AUTO,
    "powershifts6": TRANSMISSION_AUTO,
    "cvt": TRANSMISSION_AUTO,
    "cvt(вариатор)": TRANSMISSION_AUTO,
    "cvt(вариatор)": TRANSMISSION_AUTO,
    "cvt(вaриatор)": TRANSMISSION_AUTO,
    "amt": TRANSMISSION_AUTO,
    "dct": TRANSMISSION_AUTO,
    "7dct": TRANSMISSION_AUTO,
    "dsg": TRANSMISSION_AUTO,
    "6dsg": TRANSMISSION_AUTO,
    "7dsg": TRANSMISSION_AUTO,
    "pdk": TRANSMISSION_AUTO,
    "7акпп(pdk)": TRANSMISSION_AUTO,
    "7акппpdk": TRANSMISSION_AUTO,
    "8акпп(pdk)": TRANSMISSION_AUTO,
    "редуктор": TRANSMISSION_AUTO,
    # Механика
    "mt": TRANSMISSION_MANUAL,
    "мт": TRANSMISSION_MANUAL,
    "мt": TRANSMISSION_MANUAL,
    "m/t": TRANSMISSION_MANUAL,
    "м/t": TRANSMISSION_MANUAL,
    "мех.": TRANSMISSION_MANUAL,
    "мкп": TRANSMISSION_MANUAL,
    "мкпп": TRANSMISSION_MANUAL,
    "5mt": TRANSMISSION_MANUAL,
    "5мт": TRANSMISSION_MANUAL,
    "5m": TRANSMISSION_MANUAL,
    "5м": TRANSMISSION_MANUAL,
    "6mt": TRANSMISSION_MANUAL,
    "6мт": TRANSMISSION_MANUAL,
    "6m/t": TRANSMISSION_MANUAL,
    # Некорректные значения / не тип трансмиссии
    "4wd": "NA",
    "передний": "NA",
    "0": "NA",
    "#н/д": "NA",
    "tdi": "NA",
}

MONTH_TO_NUMBER = {
    "Январь": 1,
    "Февраль": 2,
    "Март": 3,
    "Апрель": 4,
    "Май": 5,
    "Июнь": 6,
    "Июль": 7,
    "Август": 8,
    "Сентябрь": 9,
    "Октябрь": 10,
    "Ноябрь": 11,
    "Декабрь": 12,
}

COMPANY_ALIASES = {
    "автокапитал": "Autokapital",
    "каспиан моторс": "Caspian Motors",
    "ммс рус": "MMC RUS",
    "равон моторс казахстан": "Ravon Motors Kazakstan",
    "меркур авто": "Mercur Auto",
    "mercur autos": "Mercur Auto",
    "хино моторс казахстан": "Hino Motors",
}

INVALID_ENGINE_VOLUME_MARKERS = [
    "л.с",
    "лс",
    "kwh",
]

CATEGORY_COLUMNS = [
    COL_FUEL_TYPE,
    COL_TRANSMISSION,
    COL_DRIVE_TYPE,
    COL_SEGMENTATION_2013,
    COL_CLASS_2013,
]
