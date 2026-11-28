# Real-time Banking Fraud Detection

**Project 1 of 16 in [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab)** - Machine Learning - lead language: **Both**

Event-driven fraud scoring for banking transactions: Kafka stream in, explainable ML decision out in under 50 ms.

## What you will build

**Java**

- Spring Boot scoring service and Kafka Streams consumer
- Rules engine (Drools) combined with the ML score
- Case-management API for fraud analysts

**Python**

- XGBoost/LightGBM training with imbalance handling (SMOTE, class weights)
- SHAP explanations for every decision
- Model export to ONNX for Java inference

## Architecture at a glance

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

Start with the [tutorial](tutorial/01-setup.md).
