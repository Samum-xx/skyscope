"""Конфигурация проекта skyscope."""

import os

from dotenv import load_dotenv

load_dotenv()

# --- База данных ---
DB_PARAMS = {
    "dbname": "sky_db",
    "user": "postgres",
    "password": os.getenv("DB_PASSWORD", ""),
    "host": "localhost",
    "port": 5432,
}

# --- Страны, за которыми следим (названия — как их отдаёт OpenSky) ---
COUNTRIES = [
    "Russian Federation",
    "Germany",
    "France",
    "Spain",
    "Italy",
    "Poland",
    "Kazakhstan",
    "United Kingdom",
    "Sweden",
    "Greece",
]

# --- Папка для выгрузок ---
DATA_DIR = "data"
