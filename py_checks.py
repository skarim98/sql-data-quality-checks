# My Python versions of the SQL data-quality checks.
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
