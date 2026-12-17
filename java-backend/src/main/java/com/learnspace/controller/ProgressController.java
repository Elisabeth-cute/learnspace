package com.learnspace.controller;

import com.learnspace.service.CourseProgressCalculator;
import com.learnspace.service.ProgressCalculator;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/**
 * Контроллер расчёта прогресса обучения.
 */
@RestController
@RequestMapping("/api/progress")
public class ProgressController {

    private final ProgressCalculator calculator =
        new CourseProgressCalculator();

    /**
     * Рассчитывает прогресс и определяет завершённость курса.
     */
    @PostMapping("/calculate")
    public Map<String, Object> calculate(
            @RequestBody ProgressRequest request
    ) {
        if (request.completedLessons() == null ||
            request.totalLessons() == null ||
            request.hasQuiz() == null ||
            request.quizPassed() == null) {

            throw new IllegalArgumentException(
                "Необходимо передать все параметры прогресса"
            );
        }

        int progress = calculator.calculateProgress(
            request.completedLessons(),
            request.totalLessons()
        );

        boolean completed = calculator.isCourseCompleted(
            request.completedLessons(),
            request.totalLessons(),
            request.hasQuiz(),
            request.quizPassed()
        );

        return Map.of(
            "progress", progress,
            "completed", completed
        );
    }

    /**
     * Данные для расчёта прогресса.
     */
    public record ProgressRequest(
        Integer completedLessons,
        Integer totalLessons,
        Boolean hasQuiz,
        Boolean quizPassed
    ) {
    }
}