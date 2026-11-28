package com.saadshafi.enterpriseai.fraud.domain.rules;

import java.util.List;
import java.util.Optional;

/** The default rule set. Thresholds are constructor arguments so risk teams can tune them. */
public final class StandardRules {

    private StandardRules() {
    }

    public static List<FraudRule> defaults() {
        return List.of(
                accountDrain(),
                newDeviceHighValue(10_000),
                velocity(5),
                highAmount(1_000_000));
    }

    public static FraudRule accountDrain() {
        return facts -> facts.drainsAccount()
                && ("TRANSFER".equals(facts.type()) || "CASH_OUT".equals(facts.type()))
                ? Optional.of(new RuleHit("ACCOUNT_DRAIN", 0.8, false))
                : Optional.empty();
    }

    public static FraudRule newDeviceHighValue(double limit) {
        return facts -> facts.newDevice() && facts.amount() >= limit
                ? Optional.of(new RuleHit("NEW_DEVICE_HIGH_VALUE", 0.6, false))
                : Optional.empty();
    }

    public static FraudRule velocity(int maxPerHour) {
        return facts -> facts.transactionsLastHour() > maxPerHour
                ? Optional.of(new RuleHit("VELOCITY", 0.5, false))
                : Optional.empty();
    }

    public static FraudRule highAmount(double hardLimit) {
        return facts -> facts.amount() >= hardLimit
                ? Optional.of(new RuleHit("AMOUNT_OVER_HARD_LIMIT", 1.0, true))
                : Optional.empty();
    }
}
