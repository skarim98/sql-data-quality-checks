"""Download the original dataset from the UCI Machine Learning Repository and
convert it to data/credit_card_clients.csv with readable column names.

You only need this to re-create the CSV from the source. The CSV is already in
the repository. Needs: pip install xlrd

    python download_data.py                    # download from UCI
    python download_data.py --zip file.zip     # use a zip you downloaded yourself
"""
import argparse
import csv
import io
import urllib.request
from pathlib import Path
import zipfile

import dq

URL = "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"

# Source column -> our column. PAY_0 is September 2005 (there is no PAY_1 in the source).
SOURCE_COLUMNS = {
    "ID": "client_id", "LIMIT_BAL": "limit_bal", "SEX": "sex",
    "EDUCATION": "education", "MARRIAGE": "marriage", "AGE": "age",
    "PAY_0": "pay_status_sep", "PAY_2": "pay_status_aug", "PAY_3": "pay_status_jul",
    "PAY_4": "pay_status_jun", "PAY_5": "pay_status_may", "PAY_6": "pay_status_apr",
    "BILL_AMT1": "bill_amt_sep", "BILL_AMT2": "bill_amt_aug", "BILL_AMT3": "bill_amt_jul",
    "BILL_AMT4": "bill_amt_jun", "BILL_AMT5": "bill_amt_may", "BILL_AMT6": "bill_amt_apr",
    "PAY_AMT1": "pay_amt_sep", "PAY_AMT2": "pay_amt_aug", "PAY_AMT3": "pay_amt_jul",
    "PAY_AMT4": "pay_amt_jun", "PAY_AMT5": "pay_amt_may", "PAY_AMT6": "pay_amt_apr",
    "default payment next month": "default_next_month",
}


def main() -> None:
    import xlrd  # imported here so the rest of the project needs no packages

    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zip", type=Path, help="local copy of the UCI zip file")
    args = parser.parse_args()

    if args.zip:
        archive = zipfile.ZipFile(args.zip)
    else:
        print(f"Downloading {URL}")
        with urllib.request.urlopen(URL, timeout=120) as resp:
            archive = zipfile.ZipFile(io.BytesIO(resp.read()))
    xls_name = next(n for n in archive.namelist() if n.endswith(".xls"))
    sheet = xlrd.open_workbook(file_contents=archive.read(xls_name)).sheet_by_index(0)

    # Row 0 holds X1..X23 / Y labels; row 1 holds the real column names.
    header = [str(v).strip() for v in sheet.row_values(1)]
    if set(header) != set(SOURCE_COLUMNS):
        raise SystemExit(f"Unexpected columns in source file: {header}")
    order = [header.index(src) for src in SOURCE_COLUMNS]

    dq.DEFAULT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(dq.DEFAULT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(SOURCE_COLUMNS.values())
        for r in range(2, sheet.nrows):
            values = sheet.row_values(r)
            writer.writerow("" if values[i] == "" else int(values[i]) for i in order)
    print(f"Wrote {sheet.nrows - 2:,} rows to {dq.DEFAULT_CSV}")


if __name__ == "__main__":
    main()
