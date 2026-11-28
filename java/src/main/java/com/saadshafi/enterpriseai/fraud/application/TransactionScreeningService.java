package com.saadshafi.enterpriseai.fraud.application;

import com.saadshafi.enterpriseai.fraud.domain.model.FraudRequest;
import com.saadshafi.enterpriseai.fraud.domain.model.Prediction;
import com.saadshafi.enterpriseai.fraud.domain.model.RiskLevel;
import com.saadshafi.enterpriseai.fraud.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.fraud.domain.port.out.ModelInferencePort;
import com.saadshafi.enterpriseai.fraud.domain.rules.HybridScorer;
import com.saadshafi.enterpriseai.fraud.domain.rules.TransactionFacts;
import java.util.Map;
import java.util.Objects;

/** Use case: screen a transaction with the hybrid of ML model and business rules. */
public final class TransactionScreeningService {

    private final ModelInferencePort inference;
    private final HybridScorer scorer;
    private final RiskPolicy policy;

    public TransactionScreeningService(ModelInferencePort inference, HybridScorer scorer, RiskPolicy policy) {
        this.inference = Objects.requireNonNull(inference);
        this.scorer = Objects.requireNonNull(scorer);
        this.policy = Objects.requireNonNull(policy);
    }

    public Screening screen(TransactionFacts facts) {
        Map<String, Double> features = Map.of(
                "amount_log", Math.log1p(facts.amount()),
                "drains_account", facts.drainsAccount() ? 1.0 : 0.0,
                "is_transfer", "TRANSFER".equals(facts.type()) ? 1.0 : 0.0,
                "is_cash_out", "CASH_OUT".equals(facts.type()) ? 1.0 : 0.0,
                "night_time", facts.hourOfDay() <= 5 || facts.hourOfDay() >= 23 ? 1.0 : 0.0,
                "tx_count_1h", (double) facts.transactionsLastHour(),
                "new_device", facts.newDevice() ? 1.0 : 0.0);
        Prediction prediction = inference.predict(new FraudRequest(facts.transactionId(), features));
        HybridScorer.ScreeningOutcome outcome = scorer.score(facts, prediction.score());
        RiskLevel level = outcome.hardBlocked() ? RiskLevel.HIGH : policy.classify(outcome.finalScore());
        return new Screening(facts.transactionId(), outcome, level, prediction.modelVersion());
    }

    public record Screening(String transactionId, HybridScorer.ScreeningOutcome outcome, RiskLevel riskLevel,
            String modelVersion) {
    }
}
