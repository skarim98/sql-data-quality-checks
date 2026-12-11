# Data-quality report

Database: `credit_card.db` · Rows checked: 30,000

| # | Check | Severity | Result | Rows flagged | % of rows |
|---|-------|----------|--------|-------------:|----------:|
| 01 | Duplicate client IDs | ERROR | ✅ Pass | 0 | 0.00% |
| 02 | Missing required values | ERROR | ✅ Pass | 0 | 0.00% |
| 03 | Undocumented sex code | ERROR | ✅ Pass | 0 | 0.00% |
| 04 | Undocumented education code | ERROR | ❌ Fail | 345 | 1.15% |
| 05 | Undocumented marital status code | ERROR | ❌ Fail | 54 | 0.18% |
| 06 | Implausible age | ERROR | ✅ Pass | 0 | 0.00% |
| 07 | Non-positive credit limit | ERROR | ✅ Pass | 0 | 0.00% |
| 08 | Invalid default flag | ERROR | ✅ Pass | 0 | 0.00% |
| 09 | Undocumented repayment status code | WARNING | ⚠️ Warn | 25,939 | 86.46% |
| 10 | Negative bill amount | WARNING | ⚠️ Warn | 1,930 | 6.43% |
| 11 | Bill above credit limit | WARNING | ⚠️ Warn | 3,931 | 13.10% |
| 12 | Negative payment amount | ERROR | ✅ Pass | 0 | 0.00% |
| 13 | Duplicate customer records under different IDs | WARNING | ⚠️ Warn | 35 | 0.12% |
| 14 | Status says "paid duly" but the bill went unpaid | WARNING | ⚠️ Warn | 355 | 1.18% |

## Undocumented education code

**Rule:** education must be a code listed in ref_education (1-4).

**Why it matters:** The documentation lists 4 codes; any other value is unexplained and must be mapped or queried with the data owner.

SQL: [`sql/checks/04_invalid_education_code.sql`](../sql/checks/04_invalid_education_code.sql)

Sample of flagged rows (first 5 of 345):

| client_id | detail |
|---:|---|
| 48 | education = 5 |
| 70 | education = 5 |
| 386 | education = 5 |
| 503 | education = 6 |
| 505 | education = 6 |

## Undocumented marital status code

**Rule:** marriage must be a code listed in ref_marriage (1-3).

**Why it matters:** Same as education: an unexplained code is a gap in the data contract.

SQL: [`sql/checks/05_invalid_marriage_code.sql`](../sql/checks/05_invalid_marriage_code.sql)

Sample of flagged rows (first 5 of 54):

| client_id | detail |
|---:|---|
| 219 | marriage = 0 |
| 810 | marriage = 0 |
| 821 | marriage = 0 |
| 1020 | marriage = 0 |
| 1444 | marriage = 0 |

## Undocumented repayment status code

**Rule:** Each monthly pay_status must be a code listed in ref_pay_status (-1, 1..9).

**Why it matters:** The documentation does not explain codes such as -2 or 0. They are very common, so they are probably real business values (for example "no balance" or "minimum paid"), but nobody wrote them down. This check reports one row per client, listing the months affected.

SQL: [`sql/checks/09_undocumented_pay_status.sql`](../sql/checks/09_undocumented_pay_status.sql)

Sample of flagged rows (first 5 of 25,939):

| client_id | detail |
|---:|---|
| 1 | may=-2, apr=-2 |
| 2 | jul=0, jun=0, may=0 |
| 3 | sep=0, aug=0, jul=0, jun=0, may=0, apr=0 |
| 4 | sep=0, aug=0, jul=0, jun=0, may=0, apr=0 |
| 5 | aug=0, jun=0, may=0, apr=0 |

## Negative bill amount

**Rule:** A monthly bill statement should not be negative.

**Why it matters:** A negative bill usually means the customer overpaid (a credit balance). That can be legitimate, but it should be confirmed and handled on purpose in reports.

SQL: [`sql/checks/10_negative_bill_amount.sql`](../sql/checks/10_negative_bill_amount.sql)

Sample of flagged rows (first 5 of 1,930):

| client_id | detail |
|---:|---|
| 8 | lowest bill = -159 |
| 27 | lowest bill = -425 |
| 36 | lowest bill = -1884 |
| 38 | lowest bill = -28335 |
| 57 | lowest bill = -679 |

## Bill above credit limit

**Rule:** A monthly bill should not be more than the credit limit.

**Why it matters:** Over-limit balances can happen (fees, interest), but they are a risk signal and can also mean the limit or the bill was recorded wrongly.

SQL: [`sql/checks/11_bill_over_credit_limit.sql`](../sql/checks/11_bill_over_credit_limit.sql)

Sample of flagged rows (first 5 of 3,931):

| client_id | detail |
|---:|---|
| 6 | limit = 50000, highest bill = 64400 |
| 7 | limit = 500000, highest bill = 542653 |
| 16 | limit = 50000, highest bill = 50614 |
| 41 | limit = 360000, highest bill = 628699 |
| 50 | limit = 20000, highest bill = 20480 |

## Duplicate customer records under different IDs

**Rule:** Two clients should not share every attribute (all 24 fields apart from the ID).

**Why it matters:** Identical rows under different IDs may be the same account loaded twice. Each extra copy is reported, pointing at the lowest ID in its group.

SQL: [`sql/checks/13_duplicate_records.sql`](../sql/checks/13_duplicate_records.sql)

Sample of flagged rows (first 5 of 35):

| client_id | detail |
|---:|---|
| 14295 | same data as client 12431 |
| 10251 | same data as client 1760 |
| 17033 | same data as client 7171 |
| 19115 | same data as client 7367 |
| 27766 | same data as client 21769 |

## Status says "paid duly" but the bill went unpaid

**Rule:** If September's status is -1 (paid duly), the August bill should have been paid (pay_amt_sep > 0) unless the August bill was zero or a credit.

**Why it matters:** Cross-field consistency: two fields that describe the same event should agree. Assumption to confirm with the data owner: September's status describes the payment of the August statement.

SQL: [`sql/checks/14_paid_duly_but_overdue.sql`](../sql/checks/14_paid_duly_but_overdue.sql)

Sample of flagged rows (first 5 of 355):

| client_id | detail |
|---:|---|
| 2 | pay_status_sep = -1, bill_amt_aug = 1725, pay_amt_sep = 0 |
| 59 | pay_status_sep = -1, bill_amt_aug = 1098, pay_amt_sep = 0 |
| 116 | pay_status_sep = -1, bill_amt_aug = 17618, pay_amt_sep = 0 |
| 272 | pay_status_sep = -1, bill_amt_aug = 632, pay_amt_sep = 0 |
| 314 | pay_status_sep = -1, bill_amt_aug = 51040, pay_amt_sep = 0 |
