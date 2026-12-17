# My Python versions of the SQL data-quality checks.
import csv

from dq import Check

MIN_AGE = 18
MAX_AGE = 100

rows=[]
with open("data/credit_card_clients.csv") as f:
    for row in csv.DictReader(f):
        rows.append(row)
print("Number of rows:", len(rows))

def find_bad_ages(rows):
    """Check 06: return the client_id of all rows where the age is outside the allowed range."""
    bad_client_ids = []
    for row in rows:
        age = int(row["age"])
        if age < MIN_AGE or age > MAX_AGE:
            bad_client_ids.append(row["client_id"])
    return bad_client_ids

bad_ids = find_bad_ages(rows)
print("Check 06, bad ages:", len(bad_ids))

test_rows = [
    {"client_id": "1", "age": "17"},
    {"client_id": "2", "age": "18"},
    {"client_id": "3", "age": "100"},
    {"client_id": "4", "age": "101"},
]
print("Test result:", find_bad_ages(test_rows))

def count_values(rows, column):
    """Count the rows for each value in a column, like GROUP BY column with COUNT(*) in SQL"""
    counts = {}
    for row in rows:
        value = row[column]
        counts[value]= counts.get(value, 0) + 1
    return counts 

print("Education:", count_values(rows, "education"))

print("Marriage", count_values(rows, "marriage"))