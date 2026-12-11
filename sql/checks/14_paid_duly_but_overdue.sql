-- check: Status says "paid duly" but the bill went unpaid
-- severity: WARNING
-- rule: If September's status is -1 (paid duly), the August bill should have been paid
--       (pay_amt_sep > 0) unless the August bill was zero or a credit.
-- why: Cross-field consistency: two fields that describe the same event should agree.
--      Assumption to confirm with the data owner: September's status describes the
--      payment of the August statement.
SELECT client_id,
       'pay_status_sep = -1, bill_amt_aug = ' || bill_amt_aug ||
       ', pay_amt_sep = ' || pay_amt_sep AS detail
FROM credit_card_clients
WHERE pay_status_sep = -1
  AND bill_amt_aug > 0
  AND pay_amt_sep = 0;
