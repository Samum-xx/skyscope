"""Skyscope: посмотреть, какие колонки есть в таблице aircraft_states."""

from db_manager import get_connection


def main() -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_name = 'aircraft_states'
                ORDER BY ordinal_position
            """)
            rows = cur.fetchall()

    print("Колонки таблицы aircraft_states:")
    for name, dtype in rows:
        print(f"  {name:<20} {dtype}")


if __name__ == "__main__":
    main()
