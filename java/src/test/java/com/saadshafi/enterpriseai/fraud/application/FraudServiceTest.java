package com.saadshafi.enterpriseai.fraud.application;

import static org.assertj.core.api.Assertions.assertThat;

import com.saadshafi.enterpriseai.fraud.domain.model.Prediction;
import com.saadshafi.enterpriseai.fraud.domain.model.RiskLevel;
import com.saadshafi.enterpriseai.fraud.domain.model.FraudRequest;
import com.saadshafi.enterpriseai.fraud.domain.model.FraudResult;
import com.saadshafi.enterpriseai.fraud.domain.policy.RiskPolicy;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class FraudServiceTest {

    private final List<FraudResult> audited = new ArrayList<>();

    private FraudService serviceReturning(double score) {
        return new FraudService(
                request -> new Prediction(score, List.of("feature_a"), "test-1"),
                (request, result) -> audited.add(result),
                new RiskPolicy(0.5, 0.8));
    }

    @Test
    void classifiesHighScoresAsHighRiskAndAuditsTheDecision() {
        FraudResult result = serviceReturning(0.93).analyze(new FraudRequest("abc-123", Map.of("amount", 950.0)));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(result.modelVersion()).isEqualTo("test-1");
        assertThat(audited).containsExactly(result);
    }

    @Test
    void classifiesLowScoresAsLowRisk() {
        FraudResult result = serviceReturning(0.1).analyze(new FraudRequest("abc-123", Map.of()));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.LOW);
    }
}
