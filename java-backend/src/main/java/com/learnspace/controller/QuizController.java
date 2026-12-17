package com.learnspace.controller;

import com.learnspace.dto.QuizResult;
import com.learnspace.service.QuizService;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

/**
 * Контроллер обработки результатов квизов.
 */
@RestController
@RequestMapping("/api/quizzes")
public class QuizController {

    private final QuizService quizService = new QuizService();

    /**
     * Проверяет ответы студента.
     */
    @PostMapping("/check")
    public QuizResult checkAnswers(
            @RequestBody QuizRequest request
    ) {
        if (request.passingScore() == null) {
            throw new IllegalArgumentException(
                "Не указан проходной балл"
            );
        }

        return quizService.checkAnswers(
            request.correctAnswers(),
            request.studentAnswers(),
            request.passingScore()
        );
    }

    /**
     * Определяет лучший результат студента.
     */
    @PostMapping("/best-score")
    public Map<String, Integer> getBestScore(
            @RequestBody List<Integer> scores
    ) {
        int bestScore = quizService.getBestScore(scores);

        return Map.of("bestScore", bestScore);
    }

    /**
     * Данные для проверки квиза.
     */
    public record QuizRequest(
        Map<Long, Long> correctAnswers,
        Map<Long, Long> studentAnswers,
        Integer passingScore
    ) {
    }
}