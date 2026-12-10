"""Класс DBManager: подключение к БД PostgreSQL и чтение данных."""

import psycopg2

from config import DB_PARAMS


class DBManager:
    """Подключается к БД и возвращает данные о странах и самолётах.

    Отвечает только за чтение: запись идёт через DataRepository.
    """

    def __init__(self) -> None:
        """Подключается к базе данных с параметрами из config.DB_PARAMS."""
        self.conn = psycopg2.connect(**DB_PARAMS)

    def get_countries_and_aeroplanes_count(self) -> list[tuple]:
        """Возвращает список (страна, количество самолётов в её воздушном пространстве).

        Реализован JOIN таблиц countries и aeroplanes по внешнему ключу.
        Страны без самолётов тоже попадают в результат — LEFT JOIN.
        """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT c.name, COUNT(a.id) AS aeroplanes_count
                FROM countries c
                LEFT JOIN aeroplanes a ON a.origin_country_id = c.id
                GROUP BY c.name
                ORDER BY aeroplanes_count DESC, c.name
            """)
            return cur.fetchall()

    def get_all_aeroplanes(self) -> list[tuple]:
        """Возвращает список всех воздушных судов со всеми сохранёнными характеристиками."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT a.icao24, a.callsign, c.name, a.velocity, a.baro_altitude,
                       a.geo_altitude, a.vertical_rate, a.on_ground, a.squawk
                FROM aeroplanes a
                JOIN countries c ON c.id = a.origin_country_id
                ORDER BY a.callsign NULLS LAST, a.icao24
            """)
            return cur.fetchall()

    def get_avg_speed(self) -> float | None:
        """Возвращает среднюю скорость всех самолётов, округлённую до 2 знаков.

        NULL-скорости в расчёт не берутся; при пустой таблице вернётся None.
        """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT ROUND(AVG(velocity)::numeric, 2)
                FROM aeroplanes
                WHERE velocity IS NOT NULL
            """)
            row = cur.fetchone()
            return float(row[0]) if row and row[0] is not None else None

    def get_aeroplanes_with_higher_speed(self) -> list[tuple]:
        """Возвращает самолёты со скоростью выше средней по всей таблице."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT a.icao24, a.callsign, c.name, a.velocity
                FROM aeroplanes a
                JOIN countries c ON c.id = a.origin_country_id
                WHERE a.velocity > (
                    SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL
                )
                ORDER BY a.velocity DESC
            """)
            return cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[tuple]:
        """Возвращает самолёты, в позывном которых встречается переданный фрагмент.

        Пример: keyword='ACA' найдёт борта авиакомпании Air Canada.
        """
        pattern = f"%{keyword.upper()}%"
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT a.icao24, a.callsign, c.name, a.velocity
                FROM aeroplanes a
                JOIN countries c ON c.id = a.origin_country_id
                WHERE a.callsign ILIKE %s
                ORDER BY a.callsign
            """, (pattern,))
            return cur.fetchall()

    def close(self) -> None:
        """Закрывает соединение с базой данных."""
        self.conn.close()
