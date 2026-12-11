-- check: Implausible age
-- severity: ERROR
-- rule: A card holder must be between 18 and 100 years old.
-- why: Under-age or impossible ages point to keying errors or bad source systems.
SELECT client_id,
       'age = ' || age AS detail
FROM credit_card_clients
WHERE age < 18
   OR age > 100;
