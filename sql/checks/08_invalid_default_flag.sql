-- check: Invalid default flag
-- severity: ERROR
-- rule: default_next_month must be 0 or 1.
-- why: The target flag drives risk reporting; anything else breaks every downstream count.
SELECT client_id,
       'default_next_month = ' || default_next_month AS detail
FROM credit_card_clients
WHERE default_next_month NOT IN (0, 1);
