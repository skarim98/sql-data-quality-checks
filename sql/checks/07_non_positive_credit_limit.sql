-- check: Non-positive credit limit
-- severity: ERROR
-- rule: limit_bal must be greater than zero.
-- why: A card with no credit limit cannot carry a balance, so the record is broken.
SELECT client_id,
       'limit_bal = ' || limit_bal AS detail
FROM credit_card_clients
WHERE limit_bal <= 0;
