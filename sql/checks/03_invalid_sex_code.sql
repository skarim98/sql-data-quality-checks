-- check: Undocumented sex code
-- severity: ERROR
-- rule: sex must be a code listed in ref_sex.
-- why: Codes nobody documented cannot be reported on correctly.
SELECT c.client_id,
       'sex = ' || c.sex AS detail
FROM credit_card_clients c
LEFT JOIN ref_sex r ON r.code = c.sex
WHERE c.sex IS NOT NULL
  AND r.code IS NULL;
