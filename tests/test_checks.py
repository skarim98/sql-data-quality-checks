"""Tests for the SQL checks themselves.

A check that never fires is as useless as no check at all, so each check is run
against a small hand-made database where we know exactly which rows are bad.
Each bad row breaks exactly one rule. The test passes only if every check flags
exactly its own bad rows: nothing missed, and no false alarms.
"""
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import dq  # noqa: E402

CLEAN_IDS = [1, 2, 3, 4, 5, 100]


def make_row(client_id, **overrides):
    """A row that passes every check. Limits differ per ID so no two rows are identical."""
    row = {c: None for c in dq.COLUMNS}
    row.update(client_id=client_id, limit_bal=50_000 + client_id * 10, sex=2,
               education=2, marriage=1, age=35, default_next_month=0)
    for month in ["sep", "aug", "jul", "jun", "may", "apr"]:
        row[f"pay_status_{month}"] = -1
        row[f"bill_amt_{month}"] = 1_000
        row[f"pay_amt_{month}"] = 1_000
    row.update(overrides)
    return tuple(row[c] for c in dq.COLUMNS)


def copy_of(client_id, new_id):
    row = list(make_row(client_id))
    row[0] = new_id
    return tuple(row)


# check file stem -> (bad rows, IDs the check must flag)
PLANTED = {
    "01_duplicate_client_id": ([make_row(101), make_row(101, age=36)], {101}),
    "02_missing_values": ([make_row(102, education=None)], {102}),
    "03_invalid_sex_code": ([make_row(103, sex=3)], {103}),
    "04_invalid_education_code": ([make_row(104, education=5)], {104}),
    "05_invalid_marriage_code": ([make_row(105, marriage=0)], {105}),
    "06_implausible_age": ([make_row(106, age=16), make_row(116, age=101)], {106,116}),
    "07_non_positive_credit_limit": ([make_row(107, limit_bal=0, **{
        f"bill_amt_{m}": 0 for m in ["sep", "aug", "jul", "jun", "may", "apr"]})], {107}),
    "08_invalid_default_flag": ([make_row(108, default_next_month=2)], {108}),
    "09_undocumented_pay_status": ([make_row(109, pay_status_aug=-2)], {109}),
    "10_negative_bill_amount": ([make_row(110, bill_amt_may=-500)], {110}),
    "11_bill_over_credit_limit": ([make_row(111, bill_amt_sep=60_000)], {111}),
    "12_negative_payment_amount": ([make_row(112, pay_amt_jun=-10)], {112}),
    "13_duplicate_records": ([copy_of(100, 113)], {113}),
    "14_paid_duly_but_overdue": ([make_row(114, bill_amt_aug=5_000, pay_amt_sep=0)], {114}),
}


def build_db(rows):
    conn = sqlite3.connect(":memory:")
    dq.create_schema(conn)
    dq.insert_rows(conn, rows)
    return conn


@pytest.fixture(scope="module")
def results():
    rows = [make_row(i) for i in CLEAN_IDS]
    for bad_rows, _ in PLANTED.values():
        rows += bad_rows
    conn = build_db(rows)
    yield {r.check.check_id: r for r in dq.run_checks(conn, dq.load_checks())}
    conn.close()


def test_every_check_has_a_planted_error():
    assert {c.check_id for c in dq.load_checks()} == set(PLANTED)


@pytest.mark.parametrize("check_id", sorted(PLANTED))
def test_check_flags_exactly_the_planted_rows(results, check_id):
    flagged = {row[0] for row in results[check_id].rows}
    assert flagged == PLANTED[check_id][1]


def test_clean_data_passes_every_check():
    conn = build_db([make_row(i) for i in CLEAN_IDS])
    failing = [r.check.name for r in dq.run_checks(conn, dq.load_checks()) if not r.passed]
    conn.close()
    assert failing == []


def test_check_headers_are_complete():
    for check in dq.load_checks():
        assert check.name and check.rule and check.why, check.path.name


def test_build_database_from_csv(tmp_path):
    csv_path = tmp_path / "sample.csv"
    lines = [",".join(dq.COLUMNS)]
    lines += [",".join("" if v is None else str(v) for v in make_row(i)) for i in (1, 2)]
    lines.append(",".join("" if v is None else str(v) for v in make_row(3, age=None)))
    csv_path.write_text("\n".join(lines) + "\n")
    db_path = tmp_path / "test.db"
    assert dq.build_database(csv_path, db_path) == 3
    conn = sqlite3.connect(db_path)
    assert conn.execute("SELECT COUNT(*) FROM credit_card_clients WHERE age IS NULL").fetchone()[0] == 1
    conn.close()
