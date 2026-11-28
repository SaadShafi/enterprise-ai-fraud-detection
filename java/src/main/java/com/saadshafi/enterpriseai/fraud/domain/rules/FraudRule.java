package com.saadshafi.enterpriseai.fraud.domain.rules;

import java.util.Optional;

/** One link in the rule chain (Chain of Responsibility). */
@FunctionalInterface
public interface FraudRule {

    Optional<RuleHit> evaluate(TransactionFacts facts);
}
