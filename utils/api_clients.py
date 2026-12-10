"""Клиенты внешних API: Nominatim (координаты стран) и OpenSky (самолёты)."""

import requests

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OPENSKY_URL = "https://opensky-network.org/api/states/all"
HEADERS = {"User-Agent": "Skyscope/1.0 (educational project)"}


class NominatimClient:
    """Клиент Nominatim: координаты и границы страны по её названию."""

    def get_country_info(self, name: str) -> dict:
        """Возвращает словарь с координатами и bounding box страны.

        bounding box — кортеж (юг, запад, север, восток): рамка,
        внутри которой OpenSky будет искать самолёты.
        """
        response = requests.get(
            NOMINATIM_URL,
            params={"q": name, "format": "json", "limit": 1},
            headers=HEADERS,
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        if not data:
            raise ValueError(f"Страна не найдена в Nominatim: {name}")
        item = data[0]
        south, north, west, east = (float(v) for v in item["boundingbox"])
        return {
            "name": name,
            "latitude": float(item["lat"]),
            "longitude": float(item["lon"]),
            "bbox": (south, west, north, east),
        }


class OpenSkyClient:
    """Клиент OpenSky: текущие состояния самолётов в заданной рамке."""

    def get_states(self, bbox: tuple) -> list[dict]:
        """Возвращает список самолётов в воздушном пространстве рамки.

        Каждый самолёт — словарь с понятными ключами вместо индексов.
        """
        params = {
            "lamin": bbox[0], "lomin": bbox[1],
            "lamax": bbox[2], "lomax": bbox[3],
        }
        response = requests.get(OPENSKY_URL, params=params, headers=HEADERS, timeout=30)
        response.raise_for_status()
        raw_states = response.json().get("states") or []
        return [self._to_dict(state) for state in raw_states]

    @staticmethod
    def _to_dict(state: list) -> dict:
        """Преобразует вектор состояния OpenSky в словарь с именованными полями."""
        return {
            "icao24": state[0],
            "callsign": (state[1] or "").strip(),
            "origin_country": state[2],
            "time_position": state[3],
            "last_contact": state[4],
            "longitude": state[5],
            "latitude": state[6],
            "baro_altitude": state[7],
            "on_ground": state[8],
            "velocity": state[9],
            "vertical_rate": state[10],
            "geo_altitude": state[13],
            "squawk": state[14],
            "spi": state[15],
            "position_source": state[16],
        }
