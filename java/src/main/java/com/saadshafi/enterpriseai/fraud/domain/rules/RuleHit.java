package com.saadshafi.enterpriseai.fraud.domain.rules;

/** A rule that fired: its code, the minimum risk it implies, and whether it blocks outright. */
public record RuleHit(String code, double minimumScore, boolean hardBlock) {
}
