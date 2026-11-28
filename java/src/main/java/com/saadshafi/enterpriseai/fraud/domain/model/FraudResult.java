package com.saadshafi.enterpriseai.fraud.domain.model;

import java.util.List;

/** Outcome returned to callers and written to the audit trail. */
public record FraudResult(
        String subjectId,
        double score,
        RiskLevel riskLevel,
        List<String> reasons,
        String modelVersion) {

    public FraudResult {
        reasons = reasons == null ? List.of() : List.copyOf(reasons);
    }
}
