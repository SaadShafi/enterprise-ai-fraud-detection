package com.saadshafi.enterpriseai.fraud.config;

import com.saadshafi.enterpriseai.fraud.application.FraudService;
import com.saadshafi.enterpriseai.fraud.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.fraud.domain.port.in.AnalyzeFraudUseCase;
import com.saadshafi.enterpriseai.fraud.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.fraud.domain.port.out.ModelInferencePort;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Composition root: wires framework-free use cases to their adapters. */
@Configuration
public class UseCaseConfig {

    @Bean
    RiskPolicy riskPolicy(
            @Value("${risk.medium-threshold:0.5}") double medium,
            @Value("${risk.high-threshold:0.8}") double high) {
        return new RiskPolicy(medium, high);
    }

    @Bean
    AnalyzeFraudUseCase analyzeFraudUseCase(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        return new FraudService(inference, audit, policy);
    }
}
