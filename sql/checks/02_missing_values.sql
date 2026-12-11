-- check: Missing required values
-- severity: ERROR
-- rule: Key fields (ID, limit, demographics, default flag) must not be empty.
-- why: Missing values silently drop customers out of reports and models.
SELECT client_id,
       'missing: ' ||
       TRIM(
           CASE WHEN client_id          IS NULL THEN 'client_id '          ELSE '' END ||
           CASE WHEN limit_bal          IS NULL THEN 'limit_bal '          ELSE '' END ||
           CASE WHEN sex                IS NULL THEN 'sex '                ELSE '' END ||
           CASE WHEN education          IS NULL THEN 'education '          ELSE '' END ||
           CASE WHEN marriage           IS NULL THEN 'marriage '           ELSE '' END ||
           CASE WHEN age                IS NULL THEN 'age '                ELSE '' END ||
           CASE WHEN default_next_month IS NULL THEN 'default_next_month ' ELSE '' END
       ) AS detail
FROM credit_card_clients
WHERE client_id IS NULL
   OR limit_bal IS NULL
   OR sex IS NULL
   OR education IS NULL
   OR marriage IS NULL
   OR age IS NULL
   OR default_next_month IS NULL;
