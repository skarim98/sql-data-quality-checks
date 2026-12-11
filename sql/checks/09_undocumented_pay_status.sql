-- check: Undocumented repayment status code
-- severity: WARNING
-- rule: Each monthly pay_status must be a code listed in ref_pay_status (-1, 1..9).
-- why: The documentation does not explain codes such as -2 or 0. They are very common,
--      so they are probably real business values (for example "no balance" or "minimum paid"),
--      but nobody wrote them down. This check reports one row per client, listing the months affected.
WITH monthly AS (
    SELECT client_id, 'sep' AS month, pay_status_sep AS status FROM credit_card_clients
    UNION ALL SELECT client_id, 'aug', pay_status_aug FROM credit_card_clients
    UNION ALL SELECT client_id, 'jul', pay_status_jul FROM credit_card_clients
    UNION ALL SELECT client_id, 'jun', pay_status_jun FROM credit_card_clients
    UNION ALL SELECT client_id, 'may', pay_status_may FROM credit_card_clients
    UNION ALL SELECT client_id, 'apr', pay_status_apr FROM credit_card_clients
)
SELECT m.client_id,
       GROUP_CONCAT(m.month || '=' || m.status, ', ') AS detail
FROM monthly m
LEFT JOIN ref_pay_status r ON r.code = m.status
WHERE m.status IS NOT NULL
  AND r.code IS NULL
GROUP BY m.client_id;
