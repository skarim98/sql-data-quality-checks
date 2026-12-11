-- check: Bill above credit limit
-- severity: WARNING
-- rule: A monthly bill should not be more than the credit limit.
-- why: Over-limit balances can happen (fees, interest), but they are a risk signal and
--      can also mean the limit or the bill was recorded wrongly.
SELECT client_id,
       'limit = ' || limit_bal || ', highest bill = ' ||
       MAX(bill_amt_sep, bill_amt_aug, bill_amt_jul,
           bill_amt_jun, bill_amt_may, bill_amt_apr) AS detail
FROM credit_card_clients
WHERE MAX(bill_amt_sep, bill_amt_aug, bill_amt_jul,
          bill_amt_jun, bill_amt_may, bill_amt_apr) > limit_bal;
