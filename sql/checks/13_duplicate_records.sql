-- check: Duplicate customer records under different IDs
-- severity: WARNING
-- rule: Two clients should not share every attribute (all 24 fields apart from the ID).
-- why: Identical rows under different IDs may be the same account loaded twice.
--      Each extra copy is reported, pointing at the lowest ID in its group.
WITH grouped AS (
    SELECT client_id,
           MIN(client_id) OVER same_data AS first_id
    FROM credit_card_clients
    WINDOW same_data AS (
        PARTITION BY limit_bal, sex, education, marriage, age,
                     pay_status_sep, pay_status_aug, pay_status_jul,
                     pay_status_jun, pay_status_may, pay_status_apr,
                     bill_amt_sep, bill_amt_aug, bill_amt_jul,
                     bill_amt_jun, bill_amt_may, bill_amt_apr,
                     pay_amt_sep, pay_amt_aug, pay_amt_jul,
                     pay_amt_jun, pay_amt_may, pay_amt_apr,
                     default_next_month
    )
)
SELECT client_id,
       'same data as client ' || first_id AS detail
FROM grouped
WHERE client_id > first_id;
