package com.saadshafi.enterpriseai.fraud.domain.port.in;

import com.saadshafi.enterpriseai.fraud.domain.model.FraudRequest;
import com.saadshafi.enterpriseai.fraud.domain.model.FraudResult;

/** Inbound port (driving side): what the outside world can ask this service to do. */
public interface AnalyzeFraudUseCase {

    FraudResult analyze(FraudRequest request);
}
