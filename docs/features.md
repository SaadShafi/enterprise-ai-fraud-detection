# Features and API

## What's implemented

- **Synthetic PaySim-style data generator** (`ml/data.py`): realistic transaction mix with fraud patterns: account draining, odd hours, high velocity, new devices
- **Feature engineering** (`ml/features.py`): balance-error signals, account-drain flag, cyclical hour encoding, velocity and device features
- **Gradient-boosted fraud model** (`ml/model.py`): `HistGradientBoostingClassifier` with class weighting for the 1-2% fraud rate. Evaluation reports PR-AUC, ROC-AUC and recall at 90% precision, and the decision threshold is chosen on validation data
- **Per-decision explanations**: occlusion-based feature contributions return the top reasons for every score
- **Tamper-evident model artifacts**: models are saved with a SHA-256 checksum that is verified on load
- **Training CLI**: `uv run python -m fraud.ml.train --out models/fraud.joblib` prints the metrics as JSON
- **Java rules engine** (Chain of Responsibility): account drain, new device with high value, velocity and high-amount rules, combined with the ML score in a hybrid scorer. Hard-block rules override the model

## API

| Method | Path | Service | Purpose |
| --- | --- | --- | --- |
| POST | `/api/v1/transactions/screen` | Java | Rules + ML hybrid decision (JWT, scope `ai.analyze`) |
| POST | `/api/v1/transactions/analyze` | Java | ML-only score and risk level |
| POST | `/v1/transactions/score` | Python | Score a structured transaction, with reasons |
| GET | `/v1/model/metrics` | Python | Validation metrics of the loaded model |
| POST | `/v1/predict` | Python | Generic feature-vector scoring (used by Java) |
- **Real data from Kaggle**: a loader for the PaySim dataset (`ml/paysim.py`). It keeps every fraud case, samples the legitimate ones and derives velocity from `nameOrig`/`step`. A one-click GitHub Actions workflow downloads the data, trains and publishes the metrics

## Train on real Kaggle data

**Run it in the browser:** the public Kaggle notebook [Explainable Fraud Detection on PaySim](https://www.kaggle.com/code/saadshafi/explainable-fraud-detection-on-paysim) trains on the real data with this
repository's code and shows the results. Its source is in the `notebooks/` folder.

The tests and demos use built-in synthetic data, so everything runs offline. To train on the
real Kaggle dataset [`ealaxi/paysim1`](https://www.kaggle.com/datasets/ealaxi/paysim1):

**In GitHub Actions (no setup on your machine)**
1. On kaggle.com open **Settings, API, Create New Token** (downloads `kaggle.json`).
2. In this repository open **Settings, Secrets and variables, Actions** and add `KAGGLE_USERNAME`
   and `KAGGLE_KEY` from that file.
3. Open **Actions, Train on Kaggle data, Run workflow**. Metrics appear in the run summary and the
   trained model is attached as an artifact.

**Locally**
```bash
cd python
uv sync --group data            # installs the Kaggle client
uv run python -m fraud.ml.train --source kaggle --download --data data/raw --rows 500000 --metrics metrics.json
```

> PaySim note: fraudulent transactions in PaySim are cancelled, so balance columns behave
> differently for fraud rows. Treat balance-based metrics as optimistic and compare with
> `--no-balance-features`.
