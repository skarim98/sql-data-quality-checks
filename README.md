# SQL Data-Quality Checks on Real Credit Card Data

![Tests and data-quality report](https://github.com/skarim98/sql-data-quality-checks/actions/workflows/ci.yml/badge.svg)

A small, working example of how I approach data quality as a QA engineer and business systems analyst:
**write the business rules down, turn each one into a SQL check, prove each check works, and run them automatically.**

The data is real: **30,000 credit card customers from a bank in Taiwan** (2005), published by the UCI Machine Learning Repository.

## What it found

14 checks ran against all 30,000 customers. Errors are rule breaks that must be fixed or explained. Warnings are values that may be legitimate but need a business decision.

| Check | Severity | Rows flagged | What it means |
|---|---|---:|---|
| Duplicate client IDs | Error | 0 | ✅ Every ID is unique |
| Missing required values | Error | 0 | ✅ No empty key fields |
| Undocumented sex code | Error | 0 | ✅ |
| **Undocumented education code** | Error | **345** | Codes 0, 5 and 6 appear but the documentation only defines 1 to 4 |
| **Undocumented marital status code** | Error | **54** | Code 0 appears but only 1 to 3 are defined |
| Implausible age | Error | 0 | ✅ All ages are 21 to 79 |
| Non-positive credit limit | Error | 0 | ✅ |
| Invalid default flag | Error | 0 | ✅ Only 0 or 1 |
| **Undocumented repayment status code** | Warning | **25,939** | Codes -2 and 0 are used in 86% of customers but never defined |
| Negative bill amount | Warning | 1,930 | Probably overpayments (credit balances): confirm and handle on purpose |
| Bill above credit limit | Warning | 3,931 | Over-limit balances: a risk signal, or a recording error |
| Negative payment amount | Error | 0 | ✅ |
| Duplicate records under different IDs | Warning | 35 | Identical in all 24 fields; could be the same account loaded twice |
| "Paid duly" but the bill went unpaid | Warning | 355 | Two fields disagree about the same event |

Full results with sample rows: [`reports/dq_report.md`](reports/dq_report.md).

**The biggest finding is a documentation gap, not bad rows.** The repayment status codes -2 and 0 are the most common values in the file, yet the data dictionary does not mention them. Before anyone builds a report or a model on this field, someone has to ask the data owner what they mean. That is a requirements question, and catching it early is exactly what data-quality checks are for.

### What I'd raise with the data owner

**Undocumented education codes (345 customers, 1.15%).** The documentation defines education codes 1 to 4, but the data also contains 0, 5 and 6. Any report that filters on education level will leave these 345 customers out. Is this an error, or does the documentation need updating? Until that's confirmed, I'd group these codes as "Unknown" so they're still counted.

**Undocumented marital status code (54 customers, 0.18%).** The documentation defines marital codes 1 to 3, but the data also contains 0. Any report that filters on marital status will leave these 54 customers out. I'd ask the data owner what code 0 means, and whether it's the same as code 3 ("Others"). Until confirmed, I'd group these as "Unknown".

**Bills over the credit limit (3,931 customers, 13.1%).** This may not be an error, but I recommend looking into it further. Some of these customers may be struggling to pay and need support. Others may be a clerical issue, such as a credit limit that was raised but not updated. I'd check how far over the limit each customer is and whether their limit changed recently.

## How it works

```
data/credit_card_clients.csv   ->  build_database.py  ->  SQLite database
                                                            |
sql/checks/*.sql  (one rule per file)  ->  run_checks.py  ->  reports/dq_report.md
```

* **Each check is one SQL file** in [`sql/checks`](sql/checks). It returns the rows that break the rule, so an empty result means a pass. A short header says what the rule is, how serious it is and why it matters, for example:

  ```sql
  -- check: Undocumented education code
  -- severity: ERROR
  -- rule: education must be a code listed in ref_education (1-4).
  SELECT c.client_id, c.education
  FROM credit_card_clients c
  LEFT JOIN ref_education r ON r.code = c.education
  WHERE c.education IS NOT NULL
    AND r.code IS NULL;
  ```
* **Valid codes live in reference tables** (`ref_education`, `ref_marriage`, ...) in [`sql/schema.sql`](sql/schema.sql), not hard-coded in the checks, so the rules change in one place.
* SQL techniques used: `LEFT JOIN` anti-joins against reference tables, `GROUP BY ... HAVING`, `NOT IN` subqueries against reference tables, window functions (`MIN() OVER (PARTITION BY ...)`) to find duplicates, and multi-argument `MIN`/`MAX` across columns.

## Testing the tests

A check that never fires is worse than no check, because it gives false confidence. So [`tests/test_checks.py`](tests/test_checks.py) builds a tiny database where every row is clean except one deliberately broken row per rule, then asserts that:

* each check flags **exactly** its planted row (nothing missed, no false alarms),
* a fully clean dataset passes every check,
* every check file has a matching planted error, so a new check cannot be added without a test.

[GitHub Actions](.github/workflows/ci.yml) runs the tests and the full report on every push, for free.

## Run it yourself

You need Python 3.9 or later. Nothing else to install for the checks.

```bash
git clone https://github.com/skarim98/sql-data-quality-checks.git
cd sql-data-quality-checks
python build_database.py      # loads the CSV into data/credit_card.db
python run_checks.py          # prints a summary and writes reports/dq_report.md
```

To run the tests: `pip install pytest` then `pytest -v`.

To explore the data with point-and-click queries, open `data/credit_card.db` in the free [DB Browser for SQLite](https://sqlitebrowser.org/).

To add a rule: drop a new numbered `.sql` file in `sql/checks` with the same header, and add a planted bad row for it in the tests.

## Project layout

| Path | What it is |
|---|---|
| `sql/schema.sql` | Table definition and reference (lookup) tables |
| `sql/checks/` | The 14 data-quality checks, one per file |
| `run_checks.py` | Runs every check and writes the report. `--fail-on error` makes it exit with an error code, for use as a quality gate in a pipeline |
| `build_database.py` | Loads the CSV into SQLite |
| `download_data.py` | Re-creates the CSV from the original UCI file |
| `tests/` | pytest tests with planted errors |
| `reports/dq_report.md` | Latest results |

## Data source and licence

**Yeh, I-Cheng (2009). Default of Credit Card Clients [Dataset].** UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H

Licensed under [Creative Commons Attribution 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Changes made: converted from `.xls` to CSV and renamed the columns to readable names (for example `PAY_0` to `pay_status_sep`, `BILL_AMT1` to `bill_amt_sep`). The values are unchanged. The column mapping is in [`download_data.py`](download_data.py).

The code in this repository is under the [MIT licence](LICENSE).
