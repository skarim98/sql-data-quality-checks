-- check: Duplicate client IDs
-- severity: ERROR
-- rule: Every client_id must appear exactly once.
-- why: A duplicate key means one customer could be counted, billed or reported twice.
SELECT client_id,
       'appears ' || COUNT(*) || ' times' AS detail
FROM credit_card_clients
GROUP BY client_id
HAVING COUNT(*) > 1;
