"""Импорт событий и дневная сводка

    python importer.py events.jsonl [crm.db]
"""
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent

# повторы отсекаются по первичному ключу
INSERTS = {
    "lead": """
        INSERT INTO leads (source, account, external_id, visit_id, created_at)
        VALUES (:source, :account, :id, :visit_id, :at)
        ON CONFLICT DO NOTHING""",
    "visit": """
        INSERT INTO visits (id, utm_source, visited_at)
        VALUES (:id, :utm_source, :at)
        ON CONFLICT DO NOTHING""",
    "booking": """
        INSERT INTO bookings (id, lead_source, lead_account, lead_external_id, houses, nights, created_at)
        VALUES (:id, :lead_source, :lead_account, :lead_id, :houses, :nights, :at)
        ON CONFLICT DO NOTHING""",
    "booking_cancelled": """
        INSERT INTO cancellations (booking_id, cancelled_at)
        VALUES (:id, :at)
        ON CONFLICT DO NOTHING""",
    "payment": """
        INSERT INTO payments (id, booking_id, amount, paid_at)
        VALUES (:id, :booking_id, :amount, :at)
        ON CONFLICT DO NOTHING""",
}


def to_utc(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError(f"нет часового пояса во времени события: {value}")
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.executescript((HERE / "schema.sql").read_text())
    return db


def load(db, lines):
    # весь файл одной транзакцией, после сбоя грузим заново
    with db:
        for n, line in enumerate(lines, 1):
            if not line.strip():
                continue
            event = json.loads(line)
            sql = INSERTS.get(event["type"])
            if sql is None:
                raise ValueError(f"строка {n}: неизвестный тип события {event['type']!r}")
            params = {"visit_id": None, "utm_source": None, "houses": 1, **event}
            params["at"] = to_utc(event["at"])
            db.execute(sql, params)


def query(db, name):
    return db.execute((HERE / name).read_text()).fetchall()


def print_table(header, rows):
    print(" | ".join(header))
    for row in rows:
        print(" | ".join("" if v is None else str(v) for v in row))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    db = connect(sys.argv[2] if len(sys.argv) > 2 else "crm.db")
    with open(sys.argv[1], encoding="utf-8") as f:
        load(db, f)

    print_table(["day", "leads", "prepayments", "house_nights"], query(db, "report.sql"))
    print()
    print_table(["lead", "utm", "visit", "lead_at", "booking", "cancelled", "first_paid"], query(db, "chain.sql"))
    print()
    problems = query(db, "checks.sql")
    if problems:
        print_table(["problem", "ref"], problems)
    else:
        print("сверка: расхождений нет")
