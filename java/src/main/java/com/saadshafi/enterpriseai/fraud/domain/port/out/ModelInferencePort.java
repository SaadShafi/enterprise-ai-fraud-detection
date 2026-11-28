package com.saadshafi.enterpriseai.fraud.domain.port.out;

import com.saadshafi.enterpriseai.fraud.domain.model.Prediction;
import com.saadshafi.enterpriseai.fraud.domain.model.FraudRequest;

/** Outbound port (driven side): any model runtime (Python service, ONNX, DJL) can implement it. */
@FunctionalInterface
public interface ModelInferencePort {

    Prediction predict(FraudRequest request);
}
