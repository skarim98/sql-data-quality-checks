-- check: Undocumented education code
-- severity: ERROR
-- rule: education must be a code listed in ref_education (1-4).
-- why: The documentation lists 4 codes; any other value is unexplained and must be mapped or queried with the data owner.
SELECT c.client_id,
       'education = ' || c.education AS detail
FROM credit_card_clients c
LEFT JOIN ref_education r ON r.code = c.education
WHERE c.education IS NOT NULL
  AND r.code IS NULL;
