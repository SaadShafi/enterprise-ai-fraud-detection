package com.saadshafi.enterpriseai.fraud.adapter.in.web;

import com.saadshafi.enterpriseai.fraud.application.TransactionScreeningService;
import com.saadshafi.enterpriseai.fraud.domain.rules.RuleHit;
import com.saadshafi.enterpriseai.fraud.domain.rules.TransactionFacts;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.PositiveOrZero;
import jakarta.validation.constraints.Size;
import java.util.List;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Hybrid (rules + ML) screening endpoint. */
@RestController
@RequestMapping("/api/v1/transactions")
public class ScreeningController {

    private final TransactionScreeningService service;

    public ScreeningController(TransactionScreeningService service) {
        this.service = service;
    }

    @PostMapping("/screen")
    public ScreenResponse screen(@Valid @RequestBody ScreenRequest body) {
        TransactionScreeningService.Screening s = service.screen(new TransactionFacts(
                body.transactionId(), body.type(), body.amount(), body.senderBalanceBefore(),
                body.transactionsLastHour(), body.newDevice(), body.hourOfDay()));
        return new ScreenResponse(s.transactionId(), s.outcome().finalScore(), s.outcome().modelScore(),
                s.riskLevel().name(), s.outcome().hardBlocked(),
                s.outcome().hits().stream().map(RuleHit::code).toList(), s.modelVersion());
    }

    public record ScreenRequest(
            @NotBlank @Size(max = 64) @Pattern(regexp = "[A-Za-z0-9._-]+") String transactionId,
            @NotBlank @Pattern(regexp = "PAYMENT|TRANSFER|CASH_OUT|CASH_IN|DEBIT") String type,
            @PositiveOrZero double amount,
            @PositiveOrZero double senderBalanceBefore,
            @Min(0) @Max(10_000) int transactionsLastHour,
            boolean newDevice,
            @Min(0) @Max(23) int hourOfDay) {
    }

    public record ScreenResponse(String transactionId, double finalScore, double modelScore, String riskLevel,
            boolean hardBlocked, List<String> rulesFired, String modelVersion) {
    }
}
