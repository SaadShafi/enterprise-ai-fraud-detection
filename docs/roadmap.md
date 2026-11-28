# Next steps: Real-time Banking Fraud Detection

The core of this project is implemented and tested (see [Features and API](features.md)).
These are the production upgrades planned next:

- [ ] Train on the full public dataset (PaySim (synthetic mobile money), IEEE-CIS Fraud Detection (Kaggle)) and publish metrics in the model card
- [ ] Target architecture at scale: Event-driven: transaction -> Kafka -> feature enrichment -> scoring (<50 ms p99) -> decision event. Shadow deployment for new models, with drift monitoring.
- [ ] Observability: OpenTelemetry traces, Grafana dashboards, load-test results
- [ ] Hardening: rate limiting, signed model artifacts, SBOM and signed releases
- [ ] Demo video and a hosted live demo

## Target stack

- Kafka
- Kafka Streams
- Redis (online features)
- PostgreSQL
- Feast
- MLflow
- ONNX Runtime
- Grafana
