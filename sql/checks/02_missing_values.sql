-- check: Missing required values
-- severity: ERROR
-- rule: Key fields (ID, limit, demographics, default flag) must not be empty.
-- why: Missing values silently drop customers out of reports and models.
--      The report shows the key fields, so the empty ones (NULL) are easy to spot.
SELECT client_id,
       limit_bal,
       sex,
       education,
       marriage,
       age,
       default_next_month
FROM credit_card_clients
WHERE client_id IS NULL
   OR limit_bal IS NULL
   OR sex IS NULL
   OR education IS NULL
   OR marriage IS NULL
   OR age IS NULL
   OR default_next_month IS NULL;
