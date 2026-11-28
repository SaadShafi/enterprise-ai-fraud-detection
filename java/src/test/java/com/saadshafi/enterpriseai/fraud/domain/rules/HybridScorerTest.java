package com.saadshafi.enterpriseai.fraud.domain.rules;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.api.Test;

class HybridScorerTest {

    private final HybridScorer scorer = new HybridScorer(StandardRules.defaults());

    @Test
    void accountDrainRaisesScoreAboveModel() {
        var facts = new TransactionFacts("t1", "TRANSFER", 5_000, 5_000, 1, false, 14);
        var outcome = scorer.score(facts, 0.1);
        assertThat(outcome.finalScore()).isEqualTo(0.8);
        assertThat(outcome.hits()).extracting(RuleHit::code).containsExactly("ACCOUNT_DRAIN");
    }

    @Test
    void hardLimitBlocksRegardlessOfModel() {
        var facts = new TransactionFacts("t2", "PAYMENT", 2_000_000, 9_000_000, 0, false, 10);
        var outcome = scorer.score(facts, 0.01);
        assertThat(outcome.hardBlocked()).isTrue();
        assertThat(outcome.finalScore()).isEqualTo(1.0);
    }

    @Test
    void cleanTransactionKeepsModelScore() {
        var facts = new TransactionFacts("t3", "PAYMENT", 50, 9_000, 1, false, 13);
        assertThat(scorer.score(facts, 0.12).finalScore()).isEqualTo(0.12);
        assertThat(scorer.score(facts, 0.12).hits()).isEmpty();
    }

    @Test
    void factsValidateInput() {
        assertThatThrownBy(() -> new TransactionFacts("t4", "PAYMENT", -1, 0, 0, false, 1))
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> new TransactionFacts("t5", "PAYMENT", 1, 0, 0, false, 24))
                .isInstanceOf(IllegalArgumentException.class);
    }
}
