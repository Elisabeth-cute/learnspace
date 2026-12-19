package com.learnspace.controller;

import com.learnspace.dto.StreakResult;
import com.learnspace.service.StreakService;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDate;
import java.time.ZoneId;
import java.util.List;

/**
 * Контроллер расчёта серии учебной активности.
 */
@RestController
@RequestMapping("/api/streak")
public class StreakController {

    private final StreakService streakService =
        new StreakService();

    /**
     * Рассчитывает текущую и максимальную серии обучения.
     */
    @PostMapping("/calculate")
    public StreakResult calculate(
            @RequestBody StreakRequest request
    ) {
        LocalDate today = LocalDate.now(
            ZoneId.of("Europe/Moscow")
        );

        return streakService.calculateStreak(
            request.activityDates(),
            today
        );
    }

    /**
     * Данные об учебной активности студента.
     */
    public record StreakRequest(
        List<LocalDate> activityDates
    ) {
    }
}