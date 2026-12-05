# Customer Churn Analysis Using a Public Telecom Dataset

MBA (Data Science & Business Analytics) project, Semester 4
**Author:** Anikesh (PGO25363127) | **Guide:** Dr. Shilpa Sharma | **Place:** Agra

## Objective
Find the factors linked with customer churn in a telecom company, estimate the revenue affected, and predict churn using Logistic Regression and Random Forest.

## Dataset
IBM Telco Customer Churn (Kaggle): https://www.kaggle.com/datasets/yeanzc/telco-customer-churn-ibm-dataset
7,043 customers, 33 columns. Download `Telco_customer_churn.xlsx` and keep it in the same folder as the Python script.

## Tools
Python (pandas, SciPy, scikit-learn, matplotlib), SQL, Excel, Power BI, Git/GitHub

## Folder structure
```
data/      cleaned data (telco_clean.csv)
python/    churn_analysis.py  -> cleaning, EDA, chi-square, t-test, models, charts
sql/       churn_analysis_queries.sql -> 11 business queries
excel/     Churn_Summary.xlsx -> COUNTIFS / SUMIFS summary
powerbi/   dashboard notes (see below)
reports/   final project report (.docx)
```

## How to run
```
pip install -r requirements.txt
cd python
python churn_analysis.py
```

## Key results
- Churn rate 26.54% (1,869 of 7,043); churned customers = 30.5% of monthly revenue
- Month-to-month 42.71% vs two-year 2.83%; fiber optic 41.89%; electronic check 45.29%; first 12 months 47.44%
- Random Forest: accuracy 75.87%, recall 81.02%, ROC-AUC 0.854

## Power BI dashboard: steps
1. Power BI Desktop -> Get Data -> Excel/CSV -> load `data/telco_clean.csv`.
2. Power Query: confirm Total Charges is a decimal number; add column `Tenure Group` (Conditional Column on Tenure Months).
3. Add DAX measures:
```
Total Customers = COUNTROWS(telco_clean)
Churned Customers = SUM(telco_clean[Churn Value])
Churn Rate % = DIVIDE([Churned Customers], [Total Customers])
Revenue Lost = CALCULATE(SUM(telco_clean[Monthly Charges]), telco_clean[Churn Value] = 1)
```
4. Page 1 (Overview): 4 KPI cards (Total Customers, Churned Customers, Churn Rate %, Revenue Lost) + slicers (Contract, Internet Service, Gender, Senior Citizen).
5. Visuals: clustered bar (Contract vs Churn Rate %), bar (Payment Method vs Churn Rate %), column (Tenure Group vs Churn Rate %), bar (Churn Reason, top 10 by count), map (Latitude/Longitude, size = Churned Customers).
6. Take a screenshot of the finished dashboard and paste it in the report (Section 4.10) in place of the yellow placeholder. Save the .pbix in `powerbi/`.

## Git commands
```
git init
git add .
git commit -m "Customer churn analysis project"
git branch -M main
git remote add origin https://github.com/<your-username>/customer-churn-analysis.git
git push -u origin main
```
