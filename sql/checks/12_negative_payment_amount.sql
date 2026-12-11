-- check: Negative payment amount
-- severity: ERROR
-- rule: A payment amount cannot be negative.
-- why: A negative payment is not a payment; refunds or reversals belong in another field.
SELECT client_id,
       'lowest payment = ' || MIN(pay_amt_sep, pay_amt_aug, pay_amt_jul,
                                  pay_amt_jun, pay_amt_may, pay_amt_apr) AS detail
FROM credit_card_clients
WHERE MIN(pay_amt_sep, pay_amt_aug, pay_amt_jul,
          pay_amt_jun, pay_amt_may, pay_amt_apr) < 0;
