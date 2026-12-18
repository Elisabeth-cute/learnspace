package com.learnspace.service;

import com.learnspace.dto.QuizResult;

import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

class QuizServiceTest {

    private final QuizService quizService = new QuizService();

    private final Map<Long, Long> correctAnswers = Map.of(
        1L, 2L,
        2L, 7L,
        3L, 9L,
        4L, 16L,
        5L, 18L
    );

    // Все ответы правильные
    @Test
    void testAllAnswersCorrect() {

        QuizResult result = quizService.checkAnswers(
            correctAnswers,
            correctAnswers,
            80
        );

        assertEquals(5, result.getCorrectAnswers());
        assertEquals(5, result.getTotalQuestions());
        assertEquals(100, result.getScore());
        assertTrue(result.isPassed());
    }

    // Проверка результата на границе проходного балла
    @Test
    void testPassingScore() {

        Map<Long, Long> answers = Map.of(
            1L, 2L,
            2L, 7L,
            3L, 9L,
            4L, 15L,
            5L, 18L
        );

        QuizResult result = quizService.checkAnswers(
            correctAnswers,
            answers,
            80
        );

        assertEquals(4, result.getCorrectAnswers());
        assertEquals(80, result.getScore());
        assertTrue(result.isPassed());
    }

    // Недостаточное количество правильных ответов
    @Test
    void testFailedQuiz() {

        Map<Long, Long> answers = Map.of(
            1L, 1L,
            2L, 6L,
            3L, 9L,
            4L, 16L,
            5L, 18L
        );

        QuizResult result = quizService.checkAnswers(
            correctAnswers,
            answers,
            80
        );

        assertEquals(3, result.getCorrectAnswers());
        assertEquals(60, result.getScore());
        assertFalse(result.isPassed());
    }

    // Проверка неполного набора ответов
    @Test
    void testMissingAnswers() {

        Map<Long, Long> answers = Map.of(
            1L, 2L,
            2L, 7L
        );

        assertThrows(
            IllegalArgumentException.class,
            () -> quizService.checkAnswers(
                correctAnswers,
                answers,
                80
            )
        );
    }

    // Проверка определения лучшего результата
    @Test
    void testBestScore() {

        List<Integer> scores = List.of(
            20, 40, 100, 60, 80
        );

        int result = quizService.getBestScore(scores);

        assertEquals(100, result);
    }
}