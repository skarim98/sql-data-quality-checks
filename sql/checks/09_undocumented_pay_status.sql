-- check: Undocumented repayment status code
-- severity: WARNING
-- rule: Each monthly pay_status must be a code listed in ref_pay_status (-1, 1..9).
-- why: The documentation does not explain codes such as -2 or 0. They are very common,
--      so they are probably real business values (for example "no balance" or "minimum paid"),
--      but nobody wrote them down. This check reports one row per client, showing all six months.
SELECT client_id,
       pay_status_sep, pay_status_aug, pay_status_jul,
       pay_status_jun, pay_status_may, pay_status_apr
FROM credit_card_clients
WHERE pay_status_sep NOT IN (SELECT code FROM ref_pay_status)
   OR pay_status_aug NOT IN (SELECT code FROM ref_pay_status)
   OR pay_status_jul NOT IN (SELECT code FROM ref_pay_status)
   OR pay_status_jun NOT IN (SELECT code FROM ref_pay_status)
   OR pay_status_may NOT IN (SELECT code FROM ref_pay_status)
   OR pay_status_apr NOT IN (SELECT code FROM ref_pay_status);
