"""Shared helpers: build the SQLite database and run the SQL checks.

Only the Python standard library is used here, so nothing needs installing.
"""
from __future__ import annotations

import csv
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMA_FILE = ROOT / "sql" / "schema.sql"
CHECKS_DIR = ROOT / "sql" / "checks"
DEFAULT_CSV = ROOT / "data" / "credit_card_clients.csv"
DEFAULT_DB = ROOT / "data" / "credit_card.db"

COLUMNS = [
    "client_id", "limit_bal", "sex", "education", "marriage", "age",
    "pay_status_sep", "pay_status_aug", "pay_status_jul",
    "pay_status_jun", "pay_status_may", "pay_status_apr",
    "bill_amt_sep", "bill_amt_aug", "bill_amt_jul",
    "bill_amt_jun", "bill_amt_may", "bill_amt_apr",
    "pay_amt_sep", "pay_amt_aug", "pay_amt_jul",
    "pay_amt_jun", "pay_amt_may", "pay_amt_apr",
    "default_next_month",
]


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_FILE.read_text())


def insert_rows(conn: sqlite3.Connection, rows) -> int:
    placeholders = ", ".join("?" for _ in COLUMNS)
    sql = f"INSERT INTO credit_card_clients ({', '.join(COLUMNS)}) VALUES ({placeholders})"
    cur = conn.executemany(sql, rows)
    conn.commit()
    return cur.rowcount


def _to_int(value: str):
    """Empty cells become NULL; everything else must be a whole number."""
    value = value.strip()
    if value == "":
        return None
    return int(float(value))


def build_database(csv_path: Path = DEFAULT_CSV, db_path: Path = DEFAULT_DB) -> int:
    """Create a fresh SQLite database from the CSV. Returns the number of rows loaded."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = set(COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing columns: {sorted(missing)}")
        rows = [tuple(_to_int(r[c]) for c in COLUMNS) for r in reader]
    conn = sqlite3.connect(db_path)
    try:
        create_schema(conn)
        return insert_rows(conn, rows)
    finally:
        conn.close()


@dataclass
class Check:
    path: Path
    name: str
    severity: str
    rule: str
    why: str
    sql: str

    @property
    def check_id(self) -> str:
        return self.path.stem


@dataclass
class CheckResult:
    check: Check
    rows: list = field(default_factory=list)
    columns: list = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.rows


def load_checks(checks_dir: Path = CHECKS_DIR) -> list[Check]:
    """Read every .sql file in order. The header comments describe the check."""
    checks = []
    for path in sorted(checks_dir.glob("*.sql")):
        text = path.read_text()
        meta: dict[str, str] = {}
        last_key = None
        for line in text.splitlines():
            if not line.startswith("--"):
                break
            body = line[2:].strip()
            key, sep, value = body.partition(":")
            if sep and key.strip() in {"check", "severity", "rule", "why"}:
                last_key = key.strip()
                meta[last_key] = value.strip()
            elif last_key:
                meta[last_key] += " " + body
        severity = meta.get("severity", "ERROR").upper()
        if severity not in {"ERROR", "WARNING"}:
            raise ValueError(f"{path.name}: severity must be ERROR or WARNING")
        checks.append(Check(path, meta.get("check", path.stem), severity,
                            meta.get("rule", ""), meta.get("why", ""), text))
    return checks


def run_checks(conn: sqlite3.Connection, checks: list[Check]) -> list[CheckResult]:
    results = []
    for c in checks:
        cursor = conn.execute(c.sql)
        rows = cursor.fetchall()
        columns = [d[0] for d in cursor.description]
        results.append(CheckResult(c, rows, columns))
    return results
