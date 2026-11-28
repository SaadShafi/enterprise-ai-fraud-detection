package com.saadshafi.enterpriseai.fraud.domain.rules;

/** Facts about one transaction that business rules evaluate. */
public record TransactionFacts(
        String transactionId,
        String type,
        double amount,
        double senderBalanceBefore,
        int transactionsLastHour,
        boolean newDevice,
        int hourOfDay) {

    public TransactionFacts {
        if (transactionId == null || transactionId.isBlank()) {
            throw new IllegalArgumentException("transactionId is required");
        }
        if (amount < 0 || senderBalanceBefore < 0 || transactionsLastHour < 0) {
            throw new IllegalArgumentException("amounts and counts must be non-negative");
        }
        if (hourOfDay < 0 || hourOfDay > 23) {
            throw new IllegalArgumentException("hourOfDay must be 0-23");
        }
    }

    public boolean drainsAccount() {
        return senderBalanceBefore > 0 && amount >= 0.99 * senderBalanceBefore;
    }
}
