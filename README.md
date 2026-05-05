# Explainable Real-Time Fraud Detection for Arcis Financial

This project is a CPS6007 assessment artefact for Arcis Financial's fictional Project Meridian programme. It implements an explainable fraud detection prototype that compares multiple machine learning approaches, evaluates their trade-offs, and exposes a Streamlit interface for transaction-level risk assessment.

## Overview

The prototype is built around one central claim: Arcis should not optimise for raw detection accuracy alone. In a real-time fintech setting, the better design is a model stack that balances:

- fraud recall
- false-positive control
- inference latency
- analyst and regulator interpretability

To demonstrate that argument, the artefact:

- generates a realistic Arcis-style transaction dataset with class imbalance
- trains Logistic Regression, Random Forest, and Gradient Boosting models
- compares the models using accuracy, precision, recall, F1, ROC-AUC, average precision, and latency
- saves charts and metrics for the report
- explains live predictions with SHAP-based feature attributions
- provides a Streamlit user interface for demonstration

## Technologies Used

- Python 3.12
- pandas
- numpy
- scikit-learn
- matplotlib
- shap
- streamlit
- joblib
- reportlab

## Project Structure

```text
CPS6007 Assessment/
├── app.py
├── data/
├── docs/
├── models/
├── results/
│   ├── graphs/
│   └── metrics/
├── scripts/
├── src/
├── README.md
└── requirements.txt
```

## Installation

Create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Build the Artefact

Run the full project build:

```bash
MPLCONFIGDIR=/tmp/mplconfig python3 -m scripts.build_project
```

This command will:

- generate the synthetic dataset in `data/`
- train all three models
- save the trained artefact bundle in `models/`
- write comparison metrics to `results/metrics/`
- generate report-ready charts in `results/graphs/`

## Run the GUI

Launch the Streamlit application:

```bash
MPLCONFIGDIR=/tmp/mplconfig streamlit run app.py
```

The interface contains three views:

- `Overview`: project rationale and workflow
- `Live Prediction`: transaction input form and explanation output
- `Evaluation`: model comparison table and key charts

## Report Assets

The repository includes the submitted report PDF in:

- `docs/CPS6007_REPORT.pdf`

There is also a document generator script for rebuilding the template-based report:

```bash
python3 -m scripts.generate_template_report
```

## Dataset Note

The assessment brief uses a fictional organisation and does not mandate a specific real-world dataset. This project therefore uses a controlled synthetic transaction simulator with features chosen to mirror common fraud signals found in research, such as abnormal spend deviation, transaction velocity, device trust, cross-border activity, and risky merchant context.

That choice keeps the artefact:

- reproducible
- privacy-safe
- easy to inspect
- directly aligned with the Arcis scenario

## Outputs to Expect

After building the project you should see:

- `data/arcis_transactions.csv`
- `models/model_bundle.joblib`
- `results/metrics/model_comparison.csv`
- `results/metrics/summary.json`
- multiple evaluation charts in `results/graphs/`
- `docs/CPS6007_REPORT.pdf`
- `docs/commit_history.txt`

## Limitations

- The data is simulated rather than operational bank data.
- The models are benchmarked on tabular fraud signals only; no sequence modelling is included.
- The current explainability layer focuses on local feature attribution and plain-English summaries rather than counterfactual explanations.
- Thresholds are fixed at `0.5` for comparability; a production system would tune thresholds by business cost and queue capacity.

## Troubleshooting

- If Matplotlib reports a cache-directory problem, rerun commands with `MPLCONFIGDIR=/tmp/mplconfig`.
- If the GUI fails on first run, make sure the build step has been executed so the model bundle and metrics files exist.
- If Streamlit is not installed in your environment, reinstall dependencies from `requirements.txt`.
