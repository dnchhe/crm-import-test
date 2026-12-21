import random
from pathlib import Path

import pytest

from importer import connect, load, query

EVENTS = (Path(__file__).parent / "events.jsonl").read_text().splitlines()

# 3 заявки (А, Б, В), 1 первая предоплата (P1), 2 домо-ночи (B1)
EXPECTED = [("2026-07-10", 3, 1, 2)]


def pick(*parts):
    return next(line for line in EVENTS if all(part in line for part in parts))


def imported(*batches):
    db = connect()
    for lines in batches:
        load(db, lines)
    return db


def test_sample_totals():
    assert query(imported(EVENTS), "report.sql") == EXPECTED


def test_rerun_gives_same_totals():
    assert query(imported(EVENTS, EVENTS, EVENTS), "report.sql") == EXPECTED


@pytest.mark.parametrize("seed", range(50))
def test_any_arrival_order_gives_same_totals(seed):
    lines = EVENTS[:]
    random.Random(seed).shuffle(lines)
    assert query(imported(lines), "report.sql") == EXPECTED


def test_same_id_in_two_vk_accounts_is_two_leads():
    db = imported(EVENTS)
    rows = db.execute("SELECT account FROM leads WHERE external_id = '42' ORDER BY account").fetchall()
    assert rows == [("vk1",), ("vk2",)]


def test_repeated_payment_and_extra_payment_keep_one_first_prepayment():
    db = imported(EVENTS)
    assert db.execute("SELECT id FROM payments ORDER BY id").fetchall() == [("P1",), ("P2",)]
    assert db.execute("SELECT * FROM first_payments").fetchall() == [("B1", "2026-07-10 08:00:00")]


def test_extra_payment_arriving_first_does_not_become_first_prepayment():
    db = imported([pick('"P2"'), pick('"P1"')])
    assert db.execute("SELECT * FROM first_payments").fetchall() == [("B1", "2026-07-10 08:00:00")]


def test_visit_arriving_after_form_is_linked():
    db = imported([pick('"F1"')], [pick('"visit"')])
    chain = {row[0]: row for row in query(db, "chain.sql")}
    assert chain["tilda/site/F1"][1:3] == ("yandex", "2026-07-10 07:07:00")


def test_booking_cancelled_before_payment_is_not_sold():
    db = imported(EVENTS)
    chain = {row[4]: row for row in query(db, "chain.sql") if row[4]}
    assert chain["B2"][5] is not None
    assert chain["B2"][6] is None


def test_day_is_counted_by_moscow_time():
    # 00:30 по Москве это ещё предыдущий день по UTC
    line = '{"type": "lead", "source": "vk", "account": "vk1", "id": "7", "at": "2026-07-11T00:30:00+03:00"}'
    assert query(imported([line]), "report.sql") == [("2026-07-11", 1, 0, 0)]


def test_sample_has_no_discrepancies():
    assert query(imported(EVENTS), "checks.sql") == []


def test_orphans_show_up_in_checks():
    db = imported([pick('"P1"'), pick('"F1"'), pick('"booking"', '"B2"')])
    assert query(db, "checks.sql") == [
        ("бронь без заявки", "B2"),
        ("визит не найден", "tilda/site/F1"),
        ("платёж без брони", "P1"),
    ]
