-- check: Undocumented marital status code
-- severity: ERROR
-- rule: marriage must be a code listed in ref_marriage (1-3).
-- why: Same as education: an unexplained code is a gap in the data contract.
SELECT c.client_id,
       'marriage = ' || c.marriage AS detail
FROM credit_card_clients c
LEFT JOIN ref_marriage r ON r.code = c.marriage
WHERE c.marriage IS NOT NULL
  AND r.code IS NULL;
