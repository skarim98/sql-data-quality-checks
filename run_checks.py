"""Run every SQL check in sql/checks against the database and report the results.

Examples:
    python run_checks.py                      # summary on screen + reports/dq_report.md
    python run_checks.py --fail-on error      # exit code 1 if any ERROR check fails (for CI)
"""
import argparse
import sqlite3
import sys
from pathlib import Path

import dq

SAMPLE_ROWS = 5


def write_markdown(results, db_path: Path, out: Path, total_rows: int) -> None:
    lines = [
        "# Data-quality report",
        "",
        f"Database: `{db_path.name}` · Rows checked: {total_rows:,}",
        "",
        "| # | Check | Severity | Result | Rows flagged | % of rows |",
        "|---|-------|----------|--------|-------------:|----------:|",
    ]
    for r in results:
        status = "✅ Pass" if r.passed else ("❌ Fail" if r.check.severity == "ERROR" else "⚠️ Warn")
        pct = f"{len(r.rows) / total_rows:.2%}" if total_rows else "-"
        lines.append(f"| {r.check.check_id[:2]} | {r.check.name} | {r.check.severity} "
                     f"| {status} | {len(r.rows):,} | {pct} |")
    lines.append("")
    for r in results:
        if r.passed:
            continue
        lines += [f"## {r.check.name}", "", f"**Rule:** {r.check.rule}", "",
                  f"**Why it matters:** {r.check.why}", "",
                  f"SQL: [`sql/checks/{r.check.path.name}`](../sql/checks/{r.check.path.name})", "",
                  f"Sample of flagged rows (first {SAMPLE_ROWS} of {len(r.rows):,}):", "",
                  "| " + " | ".join(r.columns) + " |",
                  "|" + "---|" * len(r.columns)]
        lines += ["| " + " | ".join("NULL" if v is None else str(v) for v in row) + " |"
                  for row in r.rows[:SAMPLE_ROWS]]
        lines.append("")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", type=Path, default=dq.DEFAULT_DB)
    parser.add_argument("--report", type=Path, default=dq.ROOT / "reports" / "dq_report.md")
    parser.add_argument("--fail-on", choices=["error", "warning", "never"], default="never",
                        help="exit with code 1 when a check of this severity (or worse) fails")
    args = parser.parse_args()

    if not args.db.exists():
        print(f"{args.db} not found. Run: python build_database.py", file=sys.stderr)
        return 2

    conn = sqlite3.connect(args.db)
    try:
        total = conn.execute("SELECT COUNT(*) FROM credit_card_clients").fetchone()[0]
        results = dq.run_checks(conn, dq.load_checks())
    finally:
        conn.close()

    print(f"Checked {total:,} rows with {len(results)} checks\n")
    for r in results:
        label = "PASS" if r.passed else ("FAIL" if r.check.severity == "ERROR" else "WARN")
        print(f"  [{label}] {r.check.name:<55} {len(r.rows):>7,} rows")
    write_markdown(results, args.db, args.report, total)
    print(f"\nReport written to {args.report}")

    failing = {r.check.severity for r in results if not r.passed}
    if args.fail_on == "error" and "ERROR" in failing:
        return 1
    if args.fail_on == "warning" and failing:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
