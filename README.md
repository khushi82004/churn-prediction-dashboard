# Customer Churn Prediction & Retention Dashboard

An end-to-end data analytics project that predicts which telecom customers are likely to cancel, explains why, and estimates whether a retention campaign is worth the money.

**Live dashboard:** https://churn-prediction-dashboard-tm3vpmduk3mvcdauvczc7e.streamlit.app/

## Business problem

Winning a new customer costs far more than keeping an existing one. About **26.5%** of customers in this dataset churned. The goal is to:

1. Identify customers at high risk of leaving
2. Understand what drives churn
3. Decide whether a targeted retention offer is profitable

## Dataset

[Telco Customer Churn](https://github.com/IBM/telco-customer-churn-on-icp4d) (IBM): 7,043 customers, 21 columns covering contract type, tenure, services, billing and churn status.

## Approach

| Step | What I did |
|---|---|
| Cleaning | Converted `TotalCharges` to numeric (blank values are brand-new customers, set to 0), encoded `Churn` as 0/1 |
| Feature engineering | `num_services`, `avg_monthly_spend`, `tenure_group`, `is_autopay` |
| Preprocessing | Scaling and one-hot encoding inside a scikit-learn `Pipeline` to avoid data leakage |
| Modeling | Compared Logistic Regression and Gradient Boosting with class balancing, using a stratified train/test split |
| Evaluation | ROC-AUC, PR-AUC, precision and recall (accuracy alone is misleading with imbalanced classes) |
| Explainability | Permutation importance to rank churn drivers |
| Scoring | Out-of-fold churn probabilities for every customer, so no one is scored by a model trained on them |

## Results

| Model | ROC-AUC | PR-AUC |
|---|---|---|
| **Logistic Regression** (selected) | **~0.84** | ~0.64 |
| Gradient Boosting | ~0.83 | ~0.63 |

At the default 0.5 threshold, the selected model catches about **79% of customers who actually churn** (recall), with about 50% precision. The simpler model won on this small, mostly categorical dataset, and it is easier to explain.

## Key findings

- **Contract type is the strongest business signal.** Churn is 42.7% on month-to-month contracts vs 11.3% on one-year and 2.8% on two-year contracts.
- **The first year is the riskiest.** Customers in their first 12 months churn at 47.4%, falling to 9.5% after four years. Tenure is the top driver in the model.
- **Fiber optic customers churn more** (41.9%) than DSL customers (19.0%).
- **Electronic check payers churn at 45.3%**, versus roughly 15-19% for other payment methods.
- The model flags **2,342 customers as high risk**, who have a 56.7% actual churn rate and represent about **$181K in monthly revenue**.

## Dashboard features

- **Overview:** KPI cards and churn rate by contract, tenure group and payment method, plus top churn drivers
- **Who is at risk:** Risk distribution and a downloadable retention call list of active high-risk customers
- **Retention ROI simulator:** Adjust the targeting threshold, offer cost, success rate and months retained to see campaign cost and net benefit

## Business recommendations

1. Offer incentives to move month-to-month customers onto annual plans.
2. Strengthen onboarding and early check-ins during the first 12 months.
3. Investigate service quality and pricing for fiber optic customers.
4. Encourage automatic payment methods.

## Run it locally

```bash
git clone https://github.com/khushi82004/churn-prediction-dashboard.git
cd churn-prediction-dashboard
pip install -r requirements.txt
python train.py          # downloads data if missing, trains, scores customers
streamlit run app.py     # opens the dashboard
```

## Project structure

```
churn-prediction-dashboard/
├── app.py                  # Streamlit dashboard
├── train.py                # data cleaning, features, training, scoring
├── requirements.txt
├── data/                   # raw and scored customer data
└── models/                 # trained model, metrics, feature importance
```

## Limitations and next steps

- The data is a single snapshot, so validation is a random split. A production system should validate on a later time period.
- Probabilities use class weighting, so they are good for ranking customers but are not calibrated risk percentages.
- The ROI simulator uses adjustable assumptions (offer cost, success rate), not measured campaign results. A real A/B test would replace them.
- Next: add SHAP explanations for individual customers, tune and calibrate the model, and test on time-based data.

## Tech stack

Python, pandas, scikit-learn, Plotly, Streamlit