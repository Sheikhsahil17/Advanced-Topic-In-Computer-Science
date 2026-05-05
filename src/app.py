"""Streamlit interface for the Arcis fraud detection prototype."""

from __future__ import annotations

import json

import joblib
import pandas as pd
import streamlit as st

from .config import GRAPHS_DIR, METRICS_PATH, MODEL_BUNDLE_PATH, SUMMARY_PATH
from .data_simulation import feature_frame, sample_transaction
from .explain import explain_prediction

st.set_page_config(page_title="Arcis Fraud Detection", page_icon=":shield:", layout="wide")


@st.cache_resource
def load_bundle():
    return joblib.load(MODEL_BUNDLE_PATH)


@st.cache_data
def load_metrics():
    return pd.read_csv(METRICS_PATH)


@st.cache_data
def load_summary():
    return json.loads(SUMMARY_PATH.read_text())


def _collect_inputs(defaults: dict[str, float]) -> dict[str, float]:
    st.subheader("Enter Transaction Details")
    col1, col2, col3 = st.columns(3)
    with col1:
        amount = st.number_input("Amount (GBP)", 1.0, 5000.0, float(defaults["amount_gbp"]), 1.0)
        account_age = st.number_input("Account age (days)", 1, 3650, int(defaults["account_age_days"]), 1)
        tx_24h = st.number_input("Transactions in last 24h", 0, 50, int(defaults["transactions_last_24h"]), 1)
        avg_amount = st.number_input("Average amount over 7 days", 1.0, 5000.0, float(defaults["avg_amount_7d"]), 1.0)
        deviation = st.number_input("Amount deviation ratio", 0.05, 12.0, float(defaults["amount_deviation_ratio"]), 0.05)
    with col2:
        device_trust = st.slider("Device trust score", 0.0, 1.0, float(defaults["device_trust_score"]), 0.01)
        hours_since = st.number_input("Hours since previous transaction", 0.0, 120.0, float(defaults["hours_since_last_tx"]), 0.1)
        failed_logins = st.number_input("Failed logins in last 24h", 0, 10, int(defaults["failed_logins_24h"]), 1)
        merchant_risk = st.slider("Merchant risk score", 0.0, 1.0, float(defaults["merchant_risk_score"]), 0.01)
        velocity = st.number_input("Transactions in last hour", 0, 20, int(defaults["velocity_1h"]), 1)
    with col3:
        foreign = st.selectbox("Foreign transaction", [0, 1], index=int(defaults["is_foreign_transaction"]))
        high_risk = st.selectbox("High-risk country", [0, 1], index=int(defaults["is_high_risk_country"]))
        wallet = st.selectbox("Digital wallet channel", [0, 1], index=int(defaults["is_digital_wallet"]))
        night = st.selectbox("Night-time transaction", [0, 1], index=int(defaults["night_transaction"]))
        border = st.selectbox("Cross-border routing", [0, 1], index=int(defaults["cross_border"]))

    return {
        "amount_gbp": amount,
        "account_age_days": account_age,
        "transactions_last_24h": tx_24h,
        "avg_amount_7d": avg_amount,
        "amount_deviation_ratio": deviation,
        "device_trust_score": device_trust,
        "hours_since_last_tx": hours_since,
        "failed_logins_24h": failed_logins,
        "merchant_risk_score": merchant_risk,
        "velocity_1h": velocity,
        "is_foreign_transaction": foreign,
        "is_high_risk_country": high_risk,
        "is_digital_wallet": wallet,
        "night_transaction": night,
        "cross_border": border,
    }


def main() -> None:
    bundle = load_bundle()
    metrics = load_metrics()
    summary = load_summary()
    defaults = sample_transaction()

    st.markdown(
        """
        <style>
        .hero {
            padding: 1.2rem 1.4rem;
            border: 1px solid #d8c7a0;
            background: linear-gradient(135deg, rgba(223,201,166,0.55), rgba(247,244,234,0.95));
            border-radius: 18px;
            margin-bottom: 1.2rem;
        }
        .hero h1 {
            margin: 0;
            font-size: 2.2rem;
        }
        .hero p {
            margin: 0.5rem 0 0 0;
            font-size: 1rem;
            max-width: 58rem;
        }
        </style>
        <div class="hero">
            <h1>Explainable Real-Time Fraud Detection for Arcis Financial</h1>
            <p>Project Meridian prototype for balancing fraud recall, operational latency, and regulator-facing transparency across digital-first financial services.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    recommended_model_name = summary["recommended_model"]
    fraud_rate = summary["fraud_rate"]
    hero_cols = st.columns(4)
    hero_cols[0].metric("Recommended Model", recommended_model_name)
    hero_cols[1].metric("Dataset Size", f"{summary['dataset_shape'][0]:,}")
    hero_cols[2].metric("Fraud Rate", f"{fraud_rate:.2%}")
    hero_cols[3].metric("Evaluation Focus", "Precision / Recall")

    overview_tab, predict_tab, eval_tab = st.tabs(["Overview", "Live Prediction", "Evaluation"])

    with overview_tab:
        left, right = st.columns([1.2, 1])
        with left:
            st.subheader("Why this challenge matters")
            st.write(
                "Arcis processes high-volume digital payments across multiple jurisdictions. "
                "That means the fraud stack has to react quickly without becoming an opaque black box "
                "that analysts, regulators, or customers cannot interrogate."
            )
            st.write(
                "This prototype compares an interpretable baseline against stronger ensemble models, "
                "then explains each decision in plain language using SHAP feature attributions."
            )
            st.caption(
                "Decision-support note: this prototype is designed to assist analyst review, not to make an irreversible automated judgement on its own."
            )
        with right:
            architecture = GRAPHS_DIR / "system_architecture.png"
            if architecture.exists():
                st.image(str(architecture), caption="System workflow used in the report and artefact")

    with predict_tab:
        input_payload = _collect_inputs(defaults)
        input_frame = feature_frame(input_payload)
        selected_model_name = st.selectbox(
            "Model used for live prediction",
            metrics["model"].tolist(),
            index=metrics["model"].tolist().index(recommended_model_name),
        )

        if st.button("Run Fraud Assessment", type="primary"):
            model = bundle["models"][selected_model_name]
            probability = float(model.predict_proba(input_frame)[0, 1])
            prediction = "Fraud" if probability >= 0.5 else "Legitimate"
            risk_band = "High" if probability >= 0.8 else "Medium" if probability >= 0.45 else "Low"
            explanation = explain_prediction(model, bundle["X_train"], input_frame)

            col1, col2, col3 = st.columns(3)
            col1.metric("Predicted Class", prediction)
            col2.metric("Fraud Probability", f"{probability:.1%}")
            col3.metric("Risk Band", risk_band)

            st.subheader("Why This Prediction Was Made")
            st.write(explanation["summary"])
            explainer_col, action_col = st.columns([1.5, 1])
            with explainer_col:
                st.dataframe(
                    pd.DataFrame(explanation["top_features"])[["feature", "value", "direction", "shap_value"]],
                    width="stretch",
                    hide_index=True,
                )
            with action_col:
                st.markdown("**Recommended Next Step**")
                if prediction == "Fraud":
                    st.warning("Hold the transaction, trigger step-up verification, and route to analyst review.")
                else:
                    st.success("Allow the payment, record the explanation, and continue passive monitoring.")
                st.markdown("**Governance Note**")
                st.write("Explanation output should support a human decision trail rather than replace it.")

    with eval_tab:
        st.subheader("Model Comparison")
        st.dataframe(
            metrics.assign(
                accuracy=lambda df: df["accuracy"].round(3),
                precision=lambda df: df["precision"].round(3),
                recall=lambda df: df["recall"].round(3),
                f1_score=lambda df: df["f1_score"].round(3),
                roc_auc=lambda df: df["roc_auc"].round(3),
                average_precision=lambda df: df["average_precision"].round(3),
                inference_ms_per_1000=lambda df: df["inference_ms_per_1000"].round(3),
            ),
            width="stretch",
            hide_index=True,
        )
        st.info(
            f"Recommended deployment model: {recommended_model_name}. "
            "It offered the strongest balance of fraud recall, precision, and explainability in this prototype."
        )
        st.subheader("Operational Trade-off View")
        st.table(
            pd.DataFrame(
                [
                    {
                        "Model": "Logistic Regression",
                        "Best At": "Fraud capture",
                        "Main Risk": "High false-positive load",
                        "Arcis Use": "Escalation-heavy screening baseline",
                    },
                    {
                        "Model": "Random Forest",
                        "Best At": "Balanced deployment fit",
                        "Main Risk": "Higher latency than the linear baseline",
                        "Arcis Use": "Primary analyst-support model",
                    },
                    {
                        "Model": "Gradient Boosting",
                        "Best At": "Precision and low customer friction",
                        "Main Risk": "Misses more fraud than the baseline",
                        "Arcis Use": "Conservative secondary comparator",
                    },
                ]
            )
        )
        chart_cols = st.columns(2)
        image_paths = [
            GRAPHS_DIR / "model_quality_comparison.png",
            GRAPHS_DIR / "latency_comparison.png",
            GRAPHS_DIR / f"{recommended_model_name.lower().replace(' ', '_')}_confusion_matrix.png",
            GRAPHS_DIR / f"{recommended_model_name.lower().replace(' ', '_')}_feature_importance.png",
        ]
        for idx, image_path in enumerate(image_paths):
            if image_path.exists():
                chart_cols[idx % 2].image(str(image_path), caption=image_path.stem.replace("_", " ").title())


if __name__ == "__main__":
    main()
