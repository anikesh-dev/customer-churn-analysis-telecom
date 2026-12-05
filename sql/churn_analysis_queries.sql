-- Customer Churn Analysis: Telco (IBM) dataset
-- Table: telco_customer_churn (import Telco_customer_churn.xlsx as CSV; column names use underscores)
-- Author: Anikesh | PGO25363127

-- Q1. Overall churn rate
SELECT COUNT(*) AS total_customers,
       SUM(churn_value) AS churned_customers,
       ROUND(100.0 * SUM(churn_value) / COUNT(*), 2) AS churn_rate_pct
FROM telco_customer_churn;

-- Q2. Churn by contract type
SELECT contract, COUNT(*) AS customers, SUM(churn_value) AS churned,
       ROUND(100.0 * SUM(churn_value) / COUNT(*), 2) AS churn_rate_pct
FROM telco_customer_churn
GROUP BY contract
ORDER BY churn_rate_pct DESC;

-- Q3. Churn by internet service
SELECT internet_service, COUNT(*) AS customers, SUM(churn_value) AS churned,
       ROUND(100.0 * SUM(churn_value) / COUNT(*), 2) AS churn_rate_pct
FROM telco_customer_churn
GROUP BY internet_service
ORDER BY churn_rate_pct DESC;

-- Q4. Churn by payment method
SELECT payment_method, COUNT(*) AS customers, SUM(churn_value) AS churned,
       ROUND(100.0 * SUM(churn_value) / COUNT(*), 2) AS churn_rate_pct
FROM telco_customer_churn
GROUP BY payment_method
ORDER BY churn_rate_pct DESC;

-- Q5. Churn by tenure group
SELECT CASE WHEN tenure_months <= 12 THEN '0-12'
            WHEN tenure_months <= 24 THEN '13-24'
            WHEN tenure_months <= 48 THEN '25-48'
            WHEN tenure_months <= 60 THEN '49-60'
            ELSE '61-72' END AS tenure_group,
       COUNT(*) AS customers, SUM(churn_value) AS churned,
       ROUND(100.0 * SUM(churn_value) / COUNT(*), 2) AS churn_rate_pct
FROM telco_customer_churn
GROUP BY tenure_group
ORDER BY MIN(tenure_months);

-- Q6. Monthly revenue at risk (monthly charges of churned customers)
SELECT ROUND(SUM(CASE WHEN churn_value = 1 THEN monthly_charges END), 2) AS monthly_revenue_lost,
       ROUND(SUM(monthly_charges), 2) AS total_monthly_revenue,
       ROUND(100.0 * SUM(CASE WHEN churn_value = 1 THEN monthly_charges END) / SUM(monthly_charges), 2) AS pct_lost
FROM telco_customer_churn;

-- Q7. High-risk segment: month-to-month + fiber optic + tenure up to 12 months
SELECT COUNT(*) AS customers, SUM(churn_value) AS churned,
       ROUND(100.0 * SUM(churn_value) / COUNT(*), 2) AS churn_rate_pct
FROM telco_customer_churn
WHERE contract = 'Month-to-month' AND internet_service = 'Fiber optic' AND tenure_months <= 12;

-- Q8. Top 10 churn reasons
SELECT churn_reason, COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / (SELECT SUM(churn_value) FROM telco_customer_churn), 2) AS pct_of_churners
FROM telco_customer_churn
WHERE churn_value = 1
GROUP BY churn_reason
ORDER BY customers DESC
LIMIT 10;

-- Q9. Average tenure and monthly charges: churned vs retained
SELECT churn_label, ROUND(AVG(tenure_months), 2) AS avg_tenure,
       ROUND(AVG(monthly_charges), 2) AS avg_monthly_charges
FROM telco_customer_churn
GROUP BY churn_label;

-- Q10. Customers without tech support and online security (internet users)
SELECT COUNT(*) AS customers,
       ROUND(100.0 * SUM(churn_value) / COUNT(*), 2) AS churn_rate_pct
FROM telco_customer_churn
WHERE internet_service <> 'No' AND tech_support = 'No' AND online_security = 'No';

-- Q11. Churn rate by city (cities with at least 50 customers)
SELECT city, COUNT(*) AS customers,
       ROUND(100.0 * SUM(churn_value) / COUNT(*), 2) AS churn_rate_pct
FROM telco_customer_churn
GROUP BY city
HAVING COUNT(*) >= 50
ORDER BY churn_rate_pct DESC
LIMIT 5;
