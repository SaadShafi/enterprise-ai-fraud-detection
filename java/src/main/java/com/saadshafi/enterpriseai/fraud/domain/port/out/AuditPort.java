package com.saadshafi.enterpriseai.fraud.domain.port.out;

import com.saadshafi.enterpriseai.fraud.domain.model.FraudRequest;
import com.saadshafi.enterpriseai.fraud.domain.model.FraudResult;

/** Outbound port for the audit trail (log, database or event store). */
@FunctionalInterface
public interface AuditPort {

    void record(FraudRequest request, FraudResult result);
}
