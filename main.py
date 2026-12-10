"""Skyscope: сбор данных о самолётах в воздушных пространствах стран."""

import time

from config import COUNTRIES
from utils.api_clients import NominatimClient, OpenSkyClient
from utils.repository import DataRepository
from utils.db_manager import DBManager


def main() -> None:
    """Собирает данные по всем странам и показывает результат методов DBManager."""
    nominatim = NominatimClient()
    opensky = OpenSkyClient()
    repo = DataRepository()
    repo.create_tables()

    for country in COUNTRIES:
        info = nominatim.get_country_info(country)
        country_id = repo.upsert_country(info)
        states = opensky.get_states(info["bbox"])
        count = repo.upsert_states(country_id, states)
        print(f"{country}: координаты получены, самолётов сохранено: {count}")
        time.sleep(1.1)  # лимит Nominatim — не чаще запроса в секунду
    repo.close()

    db = DBManager()
    print("\nСамолёты по странам:")
    for row in db.get_countries_and_aeroplanes_count():
        print(f"  {row[0]:<20} {row[1]}")
    avg = db.get_avg_speed()
    print(f"\nСредняя скорость: {avg} м/с")
    fast = db.get_aeroplanes_with_higher_speed()
    print(f"Быстрее средней: {len(fast)} самолётов")
    for kw in ("AFL", "ACA", "BAW"):
        found = db.get_aeroplanes_with_keyword(kw)
        print(f"\nПозывные с '{kw}': {len(found)}")
        for row in found[:5]:
            print(f"  {row[1]} — {row[0]}, {row[2]}, {row[3]} м/с")
    db.close()


if __name__ == "__main__":
    main()
