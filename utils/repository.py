"""Запись данных в БД: создание таблиц и загрузка срезов о самолётах."""

import psycopg2

from config import DB_PARAMS

CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS countries (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(100) UNIQUE NOT NULL,
    latitude   DOUBLE PRECISION NOT NULL,
    longitude  DOUBLE PRECISION NOT NULL,
    south      DOUBLE PRECISION NOT NULL,
    west       DOUBLE PRECISION NOT NULL,
    north      DOUBLE PRECISION NOT NULL,
    east       DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS aeroplanes (
    id                 SERIAL PRIMARY KEY,
    icao24             VARCHAR(10) UNIQUE NOT NULL,
    callsign           VARCHAR(20),
    origin_country_id  INTEGER REFERENCES countries(id),
    time_position      BIGINT,
    last_contact       BIGINT,
    longitude          DOUBLE PRECISION,
    latitude           DOUBLE PRECISION,
    baro_altitude      DOUBLE PRECISION,
    on_ground          BOOLEAN,
    velocity           DOUBLE PRECISION,
    vertical_rate      DOUBLE PRECISION,
    geo_altitude       DOUBLE PRECISION,
    squawk             VARCHAR(10),
    spi                BOOLEAN,
    position_source    SMALLINT,
    fetched_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""

UPSERT_COUNTRY_SQL = """
INSERT INTO countries (name, latitude, longitude, south, west, north, east)
VALUES (%(name)s, %(latitude)s, %(longitude)s, %(south)s, %(west)s, %(north)s, %(east)s)
ON CONFLICT (name) DO UPDATE SET
    latitude  = EXCLUDED.latitude,
    longitude = EXCLUDED.longitude,
    south     = EXCLUDED.south,
    west      = EXCLUDED.west,
    north     = EXCLUDED.north,
    east      = EXCLUDED.east;
"""

UPSERT_AEROPLANE_SQL = """
INSERT INTO aeroplanes (
    icao24, callsign, origin_country_id, time_position, last_contact,
    longitude, latitude, baro_altitude, on_ground, velocity,
    vertical_rate, geo_altitude, squawk, spi, position_source
) VALUES (
    %(icao24)s, %(callsign)s, %(origin_country_id)s, %(time_position)s, %(last_contact)s,
    %(longitude)s, %(latitude)s, %(baro_altitude)s, %(on_ground)s, %(velocity)s,
    %(vertical_rate)s, %(geo_altitude)s, %(squawk)s, %(spi)s, %(position_source)s
)
ON CONFLICT (icao24) DO UPDATE SET
    callsign          = EXCLUDED.callsign,
    origin_country_id = EXCLUDED.origin_country_id,
    time_position     = EXCLUDED.time_position,
    last_contact      = EXCLUDED.last_contact,
    longitude         = EXCLUDED.longitude,
    latitude          = EXCLUDED.latitude,
    baro_altitude     = EXCLUDED.baro_altitude,
    on_ground         = EXCLUDED.on_ground,
    velocity          = EXCLUDED.velocity,
    vertical_rate     = EXCLUDED.vertical_rate,
    geo_altitude      = EXCLUDED.geo_altitude,
    squawk            = EXCLUDED.squawk,
    spi               = EXCLUDED.spi,
    position_source   = EXCLUDED.position_source,
    fetched_at        = NOW();
"""


class DataRepository:
    """Записывает данные в БД: создаёт таблицы и обновляет срезы."""

    def __init__(self) -> None:
        """Подключается к базе данных с параметрами из config.DB_PARAMS."""
        self.conn = psycopg2.connect(**DB_PARAMS)

    def create_tables(self) -> None:
        """Создаёт таблицы countries и aeroplanes, если их ещё нет."""
        with self.conn, self.conn.cursor() as cur:
            cur.execute(CREATE_TABLES_SQL)

    def upsert_country(self, info: dict) -> int:
        """Добавляет или обновляет страну, возвращает её id.

        info — словарь от NominatimClient: name, latitude, longitude
        и bbox (юг, запад, север, восток) для рамки воздушного пространства.
        """
        params = {
            "name": info["name"],
            "latitude": info["latitude"],
            "longitude": info["longitude"],
            "south": info["bbox"][0],
            "west": info["bbox"][1],
            "north": info["bbox"][2],
            "east": info["bbox"][3],
        }
        with self.conn, self.conn.cursor() as cur:
            cur.execute(UPSERT_COUNTRY_SQL, params)
            cur.execute("SELECT id FROM countries WHERE name = %s", (info["name"],))
            return cur.fetchone()[0]

    def upsert_states(self, country_id: int, states: list[dict]) -> int:
        """Сохраняет самолёты страны (только летающие), возвращает их количество.

        Борта на земле и без координат пропускаются: задание про самолёты
        «сейчас в воздухе». Повторные icao24 обновляются, а не дублируются.
        """
        saved = 0
        with self.conn, self.conn.cursor() as cur:
            for s in states:
                if s["on_ground"] or s["latitude"] is None or s["longitude"] is None:
                    continue
                cur.execute(UPSERT_AEROPLANE_SQL, {**s, "origin_country_id": country_id})
                saved += 1
        return saved

    def close(self) -> None:
        """Закрывает соединение с базой данных."""
        self.conn.close()
