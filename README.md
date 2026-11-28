# Real-time Banking Fraud Detection

[![Java CI](https://github.com/SaadShafi/enterprise-ai-fraud-detection/actions/workflows/java-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-fraud-detection/actions/workflows/java-ci.yml) [![Python CI](https://github.com/SaadShafi/enterprise-ai-fraud-detection/actions/workflows/python-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-fraud-detection/actions/workflows/python-ci.yml) [![CodeQL](https://github.com/SaadShafi/enterprise-ai-fraud-detection/actions/workflows/codeql.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-fraud-detection/actions/workflows/codeql.yml) ![License](https://img.shields.io/badge/license-Apache--2.0-blue) ![Java](https://img.shields.io/badge/Java-21-orange) ![Python](https://img.shields.io/badge/Python-3.12-blue)

> **Project 1 of 16** in [**Enterprise AI Lab**](https://github.com/SaadShafi/enterprise-ai-lab): open-source, production-grade AI in Java + Python.
> Category: **Machine Learning** - Lead language: **Both**

Event-driven fraud scoring for banking transactions: Kafka stream in, explainable ML decision out in under 50 ms.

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


## Architecture

```mermaid
flowchart LR
    client["Client / upstream system"] -->|HTTPS + OAuth2 JWT| api
    subgraph java["Java 21 - Spring Boot (hexagonal)"]
        api["REST adapter<br/>/api/v1/transactions"] --> uc["Use case<br/>FraudService"]
        uc --> policy["RiskPolicy<br/>(domain)"]
        uc --> audit["Audit adapter<br/>(masked)"]
        uc --> mlc["ML client adapter<br/>circuit breaker"]
    end
    subgraph py["Python 3.12 - FastAPI (clean architecture)"]
        ep["/v1/predict<br/>service token"] --> svc["PredictionService"] --> strat["ModelStrategy<br/>baseline, then trained model"]
    end
    mlc -->|REST, X-Service-Token| ep
```

| | Java (enterprise) | Python (AI) |
| --- | --- | --- |
| Role | Spring Boot scoring service and Kafka Streams consumer<br/>Rules engine (Drools) combined with the ML score<br/>Case-management API for fraud analysts | XGBoost/LightGBM training with imbalance handling (SMOTE, class weights)<br/>SHAP explanations for every decision<br/>Model export to ONNX for Java inference |
| Framework | Spring Boot 3, Java 21 | FastAPI, Python 3.12 |
| Architecture | Hexagonal (ports and adapters), enforced by ArchUnit | Clean architecture |

**Target stack:** Kafka, Kafka Streams, Redis (online features), PostgreSQL, Feast, MLflow, ONNX Runtime, Grafana

**Design patterns:** Strategy (rules vs ML vs hybrid scorer), Chain of Responsibility (rule pipeline), Feature Store, Champion/Challenger, Outbox, Circuit Breaker

**System design:** Event-driven: transaction -> Kafka -> feature enrichment -> scoring (<50 ms p99) -> decision event. Shadow deployment for new models, with drift monitoring.

**Big data:** Required: Kafka for streaming; Spark for batch feature backfill on PaySim / IEEE-CIS (millions of rows).

## Quick start

```bash
git clone https://github.com/SaadShafi/enterprise-ai-fraud-detection.git && cd enterprise-ai-fraud-detection

# Python model service
cd python && uv sync && uv run pytest
ML_ENVIRONMENT=dev uv run uvicorn fraud.main:app --reload   # http://localhost:8000/docs

# Java enterprise service (new terminal)
cd java && ./gradlew test bootRun                                  # http://localhost:8080

# Or the whole stack
cp .env.example .env && docker compose up --build
```

## Security

Security is a prerequisite here, not an afterthought:

- OAuth2/OIDC JWT with the `ai.analyze` scope, deny-by-default authorisation
- Validation at every boundary, request size limits, no internal errors leaked
- Service-to-service token (constant-time check); the service refuses to start without secrets outside dev
- Fail-safe circuit breaker: a model outage routes cases to manual review, never auto-approves
- Masked identifiers in the audit trail; non-root, minimal container images
- CodeQL, Dependabot, dependency review and pip-audit on every change

Project focus: PII tokenisation of card and account numbers; Audit trail of every decision (Event Sourcing); Explainability for regulators (SHAP reason codes).
See the [threat model](docs/security/threat-model.md) and [SECURITY.md](SECURITY.md).

## Tutorial

A step-by-step tutorial lives in [`docs/`](docs/index.md) (MkDocs Material):
[setup](docs/tutorial/01-setup.md) - [architecture](docs/tutorial/02-architecture.md) -
[Python service](docs/tutorial/03-python-model-service.md) - [Java service](docs/tutorial/04-java-service.md) -
[security](docs/tutorial/05-security.md) - [deploy and extend](docs/tutorial/06-deploy-and-extend.md)

```bash
pip install mkdocs-material && mkdocs serve   # http://localhost:8000
```

## Repository layout

```text
java/      Spring Boot service (domain, application, adapter, config)
python/    FastAPI model service (domain, application, adapters)
docs/      Tutorial, system design, ADRs, threat model, model card
.github/   CI (Java, Python, CodeQL, docs, dependency review), Dependabot, templates
```

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[Apache License 2.0](LICENSE). Built by [Muhammad Saad Shafi](https://saadshafi.com) as part of [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab).
