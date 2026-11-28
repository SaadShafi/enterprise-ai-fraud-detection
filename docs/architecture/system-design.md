# System design

## C4 level 1: context

```mermaid
flowchart TB
    user["Analyst / upstream system"] -->|uses| sys["Real-time Banking Fraud Detection"]
    sys -->|validates tokens with| idp["Identity provider (Keycloak / OIDC)"]
    sys -->|emits metrics and traces to| obs["Observability (Prometheus, Grafana, OpenTelemetry)"]
```

## C4 level 2: containers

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

## Target design

Event-driven: transaction -> Kafka -> feature enrichment -> scoring (<50 ms p99) -> decision event. Shadow deployment for new models, with drift monitoring.

## Technology choices

- Kafka
- Kafka Streams
- Redis (online features)
- PostgreSQL
- Feast
- MLflow
- ONNX Runtime
- Grafana

## Big data

Required: Kafka for streaming; Spark for batch feature backfill on PaySim / IEEE-CIS (millions of rows).

## Quality attributes

| Attribute | Approach |
| --- | --- |
| Security | OAuth2 JWT, deny by default, validation at every boundary, fail-safe defaults |
| Reliability | Circuit breaker and timeouts between services; health probes |
| Observability | Actuator and Prometheus metrics, structured logs, OpenTelemetry traces (roadmap) |
| Maintainability | Hexagonal / clean architecture, enforced by ArchUnit; ADRs for decisions |
| Evolvability | Ports and adapters: models, stores and providers swap without touching the core |
