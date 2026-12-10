"""Skyscope: сбор данных о самолётах в воздушных пространствах стран."""

import time

from config import COUNTRIES
from utils.api_clients import NominatimClient, OpenSkyClient
from utils.repository import DataRepository
from utils.db_manager import DBManager


def collect(repo: DataRepository, nominatim: NominatimClient, opensky: OpenSkyClient) -> None:
    """Собирает данные по всем странам из config.COUNTRIES и сохраняет в БД.

    Для каждой страны: координаты и рамка из Nominatim, срез самолётов
    из OpenSky, запись в базу. Пауза между запросами — лимит Nominatim
    (не чаще одного запроса в секунду).
    """
    for country in COUNTRIES:
        info = nominatim.get_country_info(country)
        country_id = repo.upsert_country(info)
        states = opensky.get_states(info["bbox"])
        count = repo.upsert_states(country_id, states)
        print(f"{country}: координаты получены, самолётов сохранено: {count}")
        time.sleep(1.1)


def report(db: DBManager) -> None:
    """Выводит результаты всех пяти методов DBManager."""
    print("\n1. Самолёты по странам:")
    for row in db.get_countries_and_aeroplanes_count():
        print(f"  {row[0]:<20} {row[1]}")

    planes = db.get_all_aeroplanes()
    print(f"\n2. Все воздушные суда (всего {len(planes)}), первые 5:")
    for row in planes[:5]:
        print(f"  {row}")

    avg = db.get_avg_speed()
    print(f"\n3. Средняя скорость: {avg} м/с")

    fast = db.get_aeroplanes_with_higher_speed()
    print(f"\n4. Быстрее средней ({len(fast)} самолётов), первые 5:")
    for row in fast[:5]:
        print(f"  {row[1]} — {row[0]}, {row[2]}, {row[3]} м/с")

    for kw in ("AFL", "ACA", "BAW"):
        found = db.get_aeroplanes_with_keyword(kw)
        print(f"\n5. Позывные с '{kw}' ({len(found)} найдено), первые 5:")
        for row in found[:5]:
            print(f"  {row[1]} — {row[0]}, {row[2]}, {row[3]} м/с")


def main() -> None:
    """Запускает сбор данных и выводит отчёт по всем методам DBManager."""
    nominatim = NominatimClient()
    opensky = OpenSkyClient()
    repo = DataRepository()
    repo.create_tables()
    try:
        collect(repo, nominatim, opensky)
    finally:
        repo.close()

    db = DBManager()
    try:
        report(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
