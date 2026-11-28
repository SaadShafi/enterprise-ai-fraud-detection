# ADR 0001: Java for the enterprise service, Python for models

**Status:** Accepted

## Context

Real-time Banking Fraud Detection needs both state-of-the-art ML tooling and enterprise-grade integration,
security and operability.

## Decision

Python owns training, evaluation and inference (XGBoost/LightGBM training with imbalance handling (SMOTE, class weights), SHAP explanations for every decision, Model export to ONNX for Java inference).
Java owns the public API, security, workflows and integration (Spring Boot scoring service and Kafka Streams consumer, Rules engine (Drools) combined with the ML score, Case-management API for fraud analysts).
They communicate over a versioned HTTP contract (`POST /v1/predict`) and, where
streaming is needed, Kafka events with a schema registry. Lead language for this project:
**Both**.

## Consequences

- Each side uses its strongest ecosystem; no logic is written twice.
- The contract must be versioned and tested on both sides.
- Two build toolchains in CI (Gradle and uv).
