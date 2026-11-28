package com.saadshafi.enterpriseai.fraud.adapter.in.web;

import com.saadshafi.enterpriseai.fraud.domain.model.FraudRequest;
import com.saadshafi.enterpriseai.fraud.domain.model.FraudResult;
import com.saadshafi.enterpriseai.fraud.domain.port.in.AnalyzeFraudUseCase;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import java.util.List;
import java.util.Map;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Driving adapter: REST API. DTOs are separate from domain types so the API can evolve safely. */
@RestController
@RequestMapping("/api/v1/transactions")
public class FraudController {

    private final AnalyzeFraudUseCase useCase;

    public FraudController(AnalyzeFraudUseCase useCase) {
        this.useCase = useCase;
    }

    @PostMapping("/analyze")
    public AnalyzeResponse analyze(@Valid @RequestBody AnalyzeRequest body) {
        FraudResult result = useCase.analyze(new FraudRequest(body.subjectId(), body.features()));
        return AnalyzeResponse.from(result);
    }

    public record AnalyzeRequest(
            @NotBlank @Size(max = 128) @Pattern(regexp = "[A-Za-z0-9._-]+") String subjectId,
            @NotNull @Size(max = FraudRequest.MAX_FEATURES) Map<String, Double> features) {
    }

    public record AnalyzeResponse(
            String subjectId, double score, String riskLevel, List<String> reasons, String modelVersion) {

        static AnalyzeResponse from(FraudResult result) {
            return new AnalyzeResponse(
                    result.subjectId(),
                    result.score(),
                    result.riskLevel().name(),
                    result.reasons(),
                    result.modelVersion());
        }
    }
}
