# My Python versions of the SQL data-quality checks.
import csv

MIN_AGE = 18
MAX_AGE = 100

ages = [24, 16, 35, 101, 18, 100]
print("Number of ages:", len(ages))
print("Allowed range:", MIN_AGE, "to", MAX_AGE)

bad_ages = []
for age in ages:
    if age < MIN_AGE or age> MAX_AGE:
        bad_ages.append(age)
print("Bad_ages:", bad_ages)

rows=[]
with open("data/credit_card_clients.csv") as f:
    for row in csv.DictReader(f):
        rows.append(row)
print("Number of rows:", len(rows))

real_bad =[]
for row in rows:
    age = int(row["age"])
    if age < MIN_AGE or age > MAX_AGE:
        real_bad.append(row["client_id"])
print("Number of bad client IDs:", len(real_bad))

