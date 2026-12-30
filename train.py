import joblib
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer # type: ignore
from sklearn.ensemble import HistGradientBoostingClassifier # type: ignore
from sklearn.inspection import permutation_importance # type: ignore
from sklearn.linear_model import LogisticRegression # type: ignore
from sklearn.metrics import (average_precision_score, classification_report, # type: ignore
                             roc_auc_score)
from sklearn.model_selection import (StratifiedKFold, cross_val_predict, # type: ignore
                                     train_test_split)
from sklearn.pipeline import Pipeline # pyright: ignore[reportMissingModuleSource]
from sklearn.preprocessing import OneHotEncoder, StandardScaler # pyright: ignore[reportMissingModuleSource]

BASE = Path(__file__).resolve().parent      # works from any folder
DATA_DIR = BASE / "data"
MODEL_DIR = BASE / "models"
DATA = DATA_DIR / "Telco-Customer-Churn.csv"
DATA_URL = ("https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/"
            "master/data/Telco-Customer-Churn.csv")
DATA_DIR.mkdir(exist_ok=True)               # creates folders automatically
MODEL_DIR.mkdir(exist_ok=True)
SEED = 42

SERVICE_COLS = ["PhoneService", "MultipleLines", "OnlineSecurity", "OnlineBackup",
                "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"]


def ensure_data():
    """Download the dataset if it is not already in the data folder."""
    if DATA.exists():
        return
    print("Dataset not found. Downloading from GitHub...")
    try:
        urllib.request.urlretrieve(DATA_URL, str(DATA))
    except Exception as e:
        raise SystemExit(
            f"Could not download the dataset ({e}).\n"
            f"Please download 'Telco Customer Churn' manually and save it as:\n  {DATA}")
    print("Downloaded:", DATA)


# ---------- 1. Load & clean ----------
def load_and_clean(path):
    df = pd.read_csv(path)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    # blank TotalCharges = brand new customers (tenure 0) -> 0 spend so far
    df["TotalCharges"] = df["TotalCharges"].fillna(0)
    df["Churn"] = (df["Churn"] == "Yes").astype(int)
    return df


# ---------- 2. Feature engineering ----------
def add_features(df):
    df = df.copy()
    df["num_services"] = sum((df[c] == "Yes").astype(int) for c in SERVICE_COLS)
    df["avg_monthly_spend"] = df["TotalCharges"] / df["tenure"].clip(lower=1)
    df["tenure_group"] = pd.cut(df["tenure"], [-1, 12, 24, 48, 72],
                                labels=["0-12m", "13-24m", "25-48m", "49-72m"]).astype(str)
    df["is_autopay"] = df["PaymentMethod"].str.contains("automatic").astype(int)
    return df


def build_preprocessor(X):
    cat = X.select_dtypes(include=["object", "string"]).columns.tolist()
    num = [c for c in X.columns if c not in cat]
    return ColumnTransformer([
        ("num", StandardScaler(), num),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat),
    ])


def main():
    ensure_data()
    df = add_features(load_and_clean(DATA))
    X = df.drop(columns=["customerID", "Churn"])
    y = df["Churn"]

    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEED)

    # ---------- 3. Compare models ----------
    candidates = {
        "logistic_regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "gradient_boosting": HistGradientBoostingClassifier(
            learning_rate=0.05, max_iter=300, class_weight="balanced", random_state=SEED),
    }
    results, fitted = {}, {}
    for name, clf in candidates.items():
        pipe = Pipeline([("prep", build_preprocessor(X)), ("clf", clf)])
        pipe.fit(X_tr, y_tr)
        proba = pipe.predict_proba(X_te)[:, 1]
        results[name] = {"roc_auc": roc_auc_score(y_te, proba),
                         "pr_auc": average_precision_score(y_te, proba)}
        fitted[name] = pipe
        print(f"{name}: {results[name]}")

    best = max(results, key=lambda k: results[k]["roc_auc"])
    print(f"\nBest model: {best}")
    model = fitted[best]
    print(classification_report(y_te, model.predict(X_te)))

    # ---------- 4. Explainability ----------
    pi = permutation_importance(model, X_te, y_te, scoring="roc_auc",
                                n_repeats=5, random_state=SEED)
    (pd.DataFrame({"feature": X.columns, "importance": pi.importances_mean})
       .sort_values("importance", ascending=False)
       .to_csv(str(MODEL_DIR / "feature_importance.csv"), index=False))

    # ---------- 5. Score every customer with out-of-fold probabilities ----------
    skf = StratifiedKFold(5, shuffle=True, random_state=SEED)
    oof = cross_val_predict(
        Pipeline([("prep", build_preprocessor(X)), ("clf", candidates[best])]),
        X, y, cv=skf, method="predict_proba")[:, 1]
    scored = df.copy()
    scored["churn_probability"] = oof
    scored["risk_band"] = pd.cut(oof, [-0.01, 0.3, 0.6, 1.0],
                                 labels=["Low", "Medium", "High"])
    scored.to_csv(str(DATA_DIR / "scored_customers.csv"), index=False)

    # ---------- 6. Save artifacts ----------
    model.fit(X, y)  # final model on all data, for future scoring
    joblib.dump(model, str(MODEL_DIR / "churn_model.joblib")) # pyright: ignore[reportUndefinedVariable]
    with open(MODEL_DIR / "metrics.json", "w") as fh:
        json.dump({"best_model": best, "test_metrics": results,
                   "baseline_churn_rate": float(y.mean())}, fh, indent=2)
    print("Saved model, metrics, feature importance and scored customers.")


if __name__ == "__main__":
    main()
