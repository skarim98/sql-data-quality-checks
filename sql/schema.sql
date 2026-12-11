-- Schema for the UCI "Default of Credit Card Clients" dataset.
-- One row per credit card holder. Monthly columns cover April to September 2005.
-- Amounts are in New Taiwan dollars (NT$).

DROP TABLE IF EXISTS credit_card_clients;
CREATE TABLE credit_card_clients (
    client_id           INTEGER,   -- ID in the source file (not enforced as a key, so we can test it)
    limit_bal           INTEGER,   -- credit limit (individual + family)
    sex                 INTEGER,   -- 1 = male, 2 = female
    education           INTEGER,   -- 1 = graduate school, 2 = university, 3 = high school, 4 = others
    marriage            INTEGER,   -- 1 = married, 2 = single, 3 = others
    age                 INTEGER,   -- years
    pay_status_sep      INTEGER,   -- repayment status: -1 = paid duly, 1..9 = months late
    pay_status_aug      INTEGER,
    pay_status_jul      INTEGER,
    pay_status_jun      INTEGER,
    pay_status_may      INTEGER,
    pay_status_apr      INTEGER,
    bill_amt_sep        INTEGER,   -- bill statement amount
    bill_amt_aug        INTEGER,
    bill_amt_jul        INTEGER,
    bill_amt_jun        INTEGER,
    bill_amt_may        INTEGER,
    bill_amt_apr        INTEGER,
    pay_amt_sep         INTEGER,   -- amount paid
    pay_amt_aug         INTEGER,
    pay_amt_jul         INTEGER,
    pay_amt_jun         INTEGER,
    pay_amt_may         INTEGER,
    pay_amt_apr         INTEGER,
    default_next_month  INTEGER    -- 1 = defaulted in October 2005, 0 = did not
);

-- Reference (lookup) tables: the valid codes, taken from the dataset's documentation.
DROP TABLE IF EXISTS ref_sex;
CREATE TABLE ref_sex (code INTEGER PRIMARY KEY, label TEXT NOT NULL);
INSERT INTO ref_sex VALUES (1, 'Male'), (2, 'Female');

DROP TABLE IF EXISTS ref_education;
CREATE TABLE ref_education (code INTEGER PRIMARY KEY, label TEXT NOT NULL);
INSERT INTO ref_education VALUES
    (1, 'Graduate school'), (2, 'University'), (3, 'High school'), (4, 'Others');

DROP TABLE IF EXISTS ref_marriage;
CREATE TABLE ref_marriage (code INTEGER PRIMARY KEY, label TEXT NOT NULL);
INSERT INTO ref_marriage VALUES (1, 'Married'), (2, 'Single'), (3, 'Others');

DROP TABLE IF EXISTS ref_pay_status;
CREATE TABLE ref_pay_status (code INTEGER PRIMARY KEY, label TEXT NOT NULL);
INSERT INTO ref_pay_status VALUES
    (-1, 'Paid duly'),
    (1, '1 month late'), (2, '2 months late'), (3, '3 months late'),
    (4, '4 months late'), (5, '5 months late'), (6, '6 months late'),
    (7, '7 months late'), (8, '8 months late'), (9, '9+ months late');
