"""Конфигурация проекта skyscope.

Настройки читаются из переменных окружения (.env) с запасными значениями:
проект запускается на любой машине без правки кода.
"""

import os

from dotenv import load_dotenv

load_dotenv()

# --- База данных ---
DB_PARAMS = {
    "dbname": os.getenv("DB_NAME", "sky_db"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
}

# --- Страны, за которыми следим (названия на английском — для Nominatim) ---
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
