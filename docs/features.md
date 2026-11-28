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
