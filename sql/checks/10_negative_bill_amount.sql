-- check: Negative bill amount
-- severity: WARNING
-- rule: A monthly bill statement should not be negative.
-- why: A negative bill usually means the customer overpaid (a credit balance). That can be
--      legitimate, but it should be confirmed and handled on purpose in reports.
SELECT client_id,
       'lowest bill = ' || MIN(bill_amt_sep, bill_amt_aug, bill_amt_jul,
                               bill_amt_jun, bill_amt_may, bill_amt_apr) AS detail
FROM credit_card_clients
WHERE MIN(bill_amt_sep, bill_amt_aug, bill_amt_jul,
          bill_amt_jun, bill_amt_may, bill_amt_apr) < 0;
