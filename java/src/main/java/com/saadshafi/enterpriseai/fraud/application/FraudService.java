package com.saadshafi.enterpriseai.fraud.application;

import com.saadshafi.enterpriseai.fraud.domain.model.Prediction;
import com.saadshafi.enterpriseai.fraud.domain.model.FraudRequest;
import com.saadshafi.enterpriseai.fraud.domain.model.FraudResult;
import com.saadshafi.enterpriseai.fraud.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.fraud.domain.port.in.AnalyzeFraudUseCase;
import com.saadshafi.enterpriseai.fraud.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.fraud.domain.port.out.ModelInferencePort;
import java.util.Objects;

/**
 * Application service (use case). Framework-free: it only knows ports, which keeps it
 * testable without Spring and lets adapters be swapped (Adapter + Strategy patterns).
 */
public final class FraudService implements AnalyzeFraudUseCase {

    private final ModelInferencePort inference;
    private final AuditPort audit;
    private final RiskPolicy policy;

    public FraudService(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        this.inference = Objects.requireNonNull(inference);
        this.audit = Objects.requireNonNull(audit);
        this.policy = Objects.requireNonNull(policy);
    }

    @Override
    public FraudResult analyze(FraudRequest request) {
        Prediction prediction = inference.predict(request);
        FraudResult result = new FraudResult(
                request.subjectId(),
                prediction.score(),
                policy.classify(prediction.score()),
                prediction.reasons(),
                prediction.modelVersion());
        audit.record(request, result);
        return result;
    }
}
