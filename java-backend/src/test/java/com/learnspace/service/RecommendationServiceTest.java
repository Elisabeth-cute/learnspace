package com.learnspace.service;

import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

class RecommendationServiceTest {

    private final RecommendationService service =
        new RecommendationService();

    private final Map<Long, Long> correctAnswers = Map.of(
        1L, 2L,
        2L, 7L,
        3L, 9L,
        4L, 16L,
        5L, 18L
    );

    private final Map<Long, Long> questionLessons = Map.of(
        1L, 1L,
        2L, 1L,
        3L, 2L,
        4L, 2L,
        5L, 2L
    );

    // Все ответы правильные
    @Test
    void testNoRecommendations() {

        List<Long> result = service.generateRecommendations(
            correctAnswers,
            correctAnswers,
            questionLessons
        );

        assertTrue(result.isEmpty());
    }

    // Одна ошибка в первом уроке
    @Test
    void testSingleRecommendation() {

        Map<Long, Long> answers = Map.of(
            1L, 1L,
            2L, 7L,
            3L, 9L,
            4L, 16L,
            5L, 18L
        );

        List<Long> result = service.generateRecommendations(
            correctAnswers,
            answers,
            questionLessons
        );

        assertEquals(List.of(1L), result);
    }

    // Несколько ошибок по одной теме
    @Test
    void testDuplicateRecommendations() {

        Map<Long, Long> answers = Map.of(
            1L, 2L,
            2L, 7L,
            3L, 10L,
            4L, 15L,
            5L, 17L
        );

        List<Long> result = service.generateRecommendations(
            correctAnswers,
            answers,
            questionLessons
        );

        assertEquals(1, result.size());
        assertTrue(result.contains(2L));
    }

    // Ошибки по разным темам
    @Test
    void testMultipleRecommendations() {

        Map<Long, Long> answers = Map.of(
            1L, 1L,
            2L, 7L,
            3L, 10L,
            4L, 16L,
            5L, 18L
        );

        List<Long> result = service.generateRecommendations(
            correctAnswers,
            answers,
            questionLessons
        );

        assertEquals(2, result.size());
        assertTrue(result.contains(1L));
        assertTrue(result.contains(2L));
    }

    // Отсутствие связи вопроса с уроком
    @Test
    void testMissingLesson() {

        Map<Long, Long> answers = Map.of(
            1L, 1L,
            2L, 7L,
            3L, 9L,
            4L, 16L,
            5L, 18L
        );

        List<Long> result = service.generateRecommendations(
            correctAnswers,
            answers,
            Map.of()
        );

        assertTrue(result.isEmpty());
    }

    // Проверка некорректных входных данных
    @Test
    void testInvalidData() {

        assertThrows(
            IllegalArgumentException.class,
            () -> service.generateRecommendations(
                correctAnswers,
                null,
                questionLessons
            )
        );
    }
}