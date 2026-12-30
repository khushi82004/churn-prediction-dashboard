import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Churn Dashboard", page_icon="📉", layout="wide")

BASE = Path(__file__).resolve().parent


@st.cache_data
def load():
    df = pd.read_csv(BASE / "data" / "scored_customers.csv")
    fi = pd.read_csv(BASE / "models" / "feature_importance.csv")
    metrics = json.load(open(BASE / "models" / "metrics.json"))
    return df, fi, metrics


if not (BASE / "data" / "scored_customers.csv").exists():
    st.error("Model outputs not found. Run `python train.py` first, "
             "then refresh this page.")
    st.stop()

df, fi, metrics = load()

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
contract = st.sidebar.multiselect("Contract", df["Contract"].unique(), df["Contract"].unique())
internet = st.sidebar.multiselect("Internet service", df["InternetService"].unique(),
                                  df["InternetService"].unique())
t_min, t_max = int(df["tenure"].min()), int(df["tenure"].max())
tenure = st.sidebar.slider("Tenure (months)", t_min, t_max, (t_min, t_max))

f = df[df["Contract"].isin(contract) & df["InternetService"].isin(internet)
       & df["tenure"].between(*tenure)]

st.title("📉 Customer Churn Dashboard")
best = metrics["best_model"].replace("_", " ").title()
st.caption(f"Model: {best} | Test ROC-AUC: "
           f"{metrics['test_metrics'][metrics['best_model']]['roc_auc']:.3f}")

tab1, tab2, tab3 = st.tabs(["Overview", "Who is at risk?", "Retention ROI simulator"])

# ---------------- Tab 1: Overview ----------------
with tab1:
    high = f[f["risk_band"] == "High"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Customers", f"{len(f):,}")
    c2.metric("Actual churn rate", f"{f['Churn'].mean():.1%}")
    c3.metric("High-risk customers", f"{len(high):,}")
    c4.metric("Monthly revenue at risk", f"${high['MonthlyCharges'].sum():,.0f}")

    left, right = st.columns(2)
    by_contract = f.groupby("Contract")["Churn"].mean().reset_index()
    left.plotly_chart(px.bar(by_contract, x="Contract", y="Churn",
                             title="Churn rate by contract type",
                             labels={"Churn": "Churn rate"}).update_yaxes(tickformat=".0%"),
                      use_container_width=True)
    by_tenure = f.groupby("tenure_group")["Churn"].mean().reset_index()
    right.plotly_chart(px.bar(by_tenure, x="tenure_group", y="Churn",
                              title="Churn rate by tenure group",
                              category_orders={"tenure_group": ["0-12m", "13-24m", "25-48m", "49-72m"]})
                       .update_yaxes(tickformat=".0%"), use_container_width=True)

    left, right = st.columns(2)
    by_pay = f.groupby("PaymentMethod")["Churn"].mean().reset_index()
    left.plotly_chart(px.bar(by_pay, x="Churn", y="PaymentMethod", orientation="h",
                             title="Churn rate by payment method").update_xaxes(tickformat=".0%"),
                      use_container_width=True)
    top_fi = fi.head(10).sort_values("importance")
    right.plotly_chart(px.bar(top_fi, x="importance", y="feature", orientation="h",
                              title="Top churn drivers (permutation importance)"),
                       use_container_width=True)

# ---------------- Tab 2: At-risk customers ----------------
with tab2:
    st.subheader("Risk distribution")
    st.plotly_chart(px.histogram(f, x="churn_probability", nbins=40, color="risk_band",
                                 color_discrete_map={"Low": "#2a9d8f", "Medium": "#e9c46a",
                                                     "High": "#e76f51"}),
                    use_container_width=True)
    st.subheader("Top at-risk customers (retention call list)")
    n = st.slider("Show top N", 10, 200, 50)
    cols = ["customerID", "churn_probability", "Contract", "tenure", "MonthlyCharges",
            "InternetService", "PaymentMethod"]
    call_list = (f[f["Churn"] == 0].sort_values("churn_probability", ascending=False)
                 .head(n)[cols])  # only customers still active
    st.dataframe(call_list.style.format({"churn_probability": "{:.1%}",
                                         "MonthlyCharges": "${:.2f}"}),
                 use_container_width=True)
    st.download_button("Download call list (CSV)", call_list.to_csv(index=False),
                       "retention_call_list.csv", "text/csv")
    st.caption("Filtered to customers who have not churned yet.")

# ---------------- Tab 3: ROI simulator ----------------
with tab3:
    st.subheader("Is a retention campaign worth it?")
    active = f[f["Churn"] == 0]
    a, b = st.columns(2)
    threshold = a.slider("Target customers with churn probability above", 0.1, 0.9, 0.5, 0.05)
    offer_cost = a.number_input("Cost per retention offer ($)", 0.0, 500.0, 25.0)
    save_rate = b.slider("Offer success rate (customers saved)", 0.05, 0.8, 0.25, 0.05)
    months_kept = b.slider("Extra months a saved customer stays", 3, 36, 12)

    targeted = active[active["churn_probability"] >= threshold]
    saved = targeted["churn_probability"].sum() * save_rate   # expected churners saved
    revenue_saved = (targeted["churn_probability"] * save_rate
                     * targeted["MonthlyCharges"] * months_kept).sum()
    cost = len(targeted) * offer_cost
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Customers targeted", f"{len(targeted):,}")
    k2.metric("Expected customers saved", f"{saved:,.0f}")
    k3.metric("Campaign cost", f"${cost:,.0f}")
    k4.metric("Net benefit", f"${revenue_saved - cost:,.0f}",
              delta=f"{(revenue_saved - cost) / cost:.0%} ROI" if cost else None)

    rows = []
    for t in [x / 20 for x in range(2, 19)]:
        tg = active[active["churn_probability"] >= t]
        rev = (tg["churn_probability"] * save_rate * tg["MonthlyCharges"] * months_kept).sum()
        rows.append({"threshold": t, "net_benefit": rev - len(tg) * offer_cost})
    st.plotly_chart(px.line(pd.DataFrame(rows), x="threshold", y="net_benefit",
                            title="Net benefit by targeting threshold", markers=True),
                    use_container_width=True)
    st.caption("Assumptions are adjustable above; expected values use the model's probabilities.")