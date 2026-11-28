package com.saadshafi.enterpriseai.fraud.config;

import com.saadshafi.enterpriseai.fraud.application.TransactionScreeningService;
import com.saadshafi.enterpriseai.fraud.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.fraud.domain.port.out.ModelInferencePort;
import com.saadshafi.enterpriseai.fraud.domain.rules.HybridScorer;
import com.saadshafi.enterpriseai.fraud.domain.rules.StandardRules;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class ScreeningConfig {

    @Bean
    HybridScorer hybridScorer() {
        return new HybridScorer(StandardRules.defaults());
    }

    @Bean
    TransactionScreeningService transactionScreeningService(
            ModelInferencePort inference, HybridScorer scorer, RiskPolicy policy) {
        return new TransactionScreeningService(inference, scorer, policy);
    }
}
