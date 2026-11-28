package com.saadshafi.enterpriseai.fraud.domain.rules;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/**
 * Combines the ML score with business rules (Strategy). The final score is the higher of the
 * model score and the strongest rule; any hard-block rule forces the maximum score.
 */
public final class HybridScorer {

    private final List<FraudRule> rules;

    public HybridScorer(List<FraudRule> rules) {
        this.rules = List.copyOf(Objects.requireNonNull(rules));
    }

    public ScreeningOutcome score(TransactionFacts facts, double modelScore) {
        List<RuleHit> hits = new ArrayList<>();
        for (FraudRule rule : rules) {
            rule.evaluate(facts).ifPresent(hits::add);
        }
        boolean blocked = hits.stream().anyMatch(RuleHit::hardBlock);
        double ruleScore = hits.stream().mapToDouble(RuleHit::minimumScore).max().orElse(0.0);
        double finalScore = blocked ? 1.0 : Math.max(modelScore, ruleScore);
        return new ScreeningOutcome(finalScore, modelScore, blocked, List.copyOf(hits));
    }

    public record ScreeningOutcome(double finalScore, double modelScore, boolean hardBlocked, List<RuleHit> hits) {
    }
}
