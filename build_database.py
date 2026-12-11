"""Load data/credit_card_clients.csv into a SQLite database (data/credit_card.db)."""
import argparse
from pathlib import Path

import dq


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=dq.DEFAULT_CSV)
    parser.add_argument("--db", type=Path, default=dq.DEFAULT_DB)
    args = parser.parse_args()
    count = dq.build_database(args.csv, args.db)
    print(f"Loaded {count:,} rows into {args.db}")


if __name__ == "__main__":
    main()
