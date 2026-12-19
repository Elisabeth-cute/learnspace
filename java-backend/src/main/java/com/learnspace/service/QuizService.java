package com.learnspace.service;

import com.learnspace.dto.QuizResult;

import java.util.List;
import java.util.Map;

/**
 * Сервис проверки итоговых квизов.
 */
public class QuizService {

    private static final int QUESTION_COUNT = 5;

    /**
     * Проверяет ответы студента и рассчитывает результат.
     */
    public QuizResult checkAnswers(
            Map<Long, Long> correctAnswers,
            Map<Long, Long> studentAnswers,
            int passingScore
    ) {
        validateAnswers(correctAnswers, studentAnswers);

        if (passingScore < 0 || passingScore > 100) {
            throw new IllegalArgumentException(
                "Некорректный проходной балл"
            );
        }

        int correctCount = 0;

        // Сравнение ответов студента с правильными ответами
        for (Long questionId : correctAnswers.keySet()) {

            Long correctAnswer = correctAnswers.get(questionId);
            Long studentAnswer = studentAnswers.get(questionId);

            if (correctAnswer.equals(studentAnswer)) {
                correctCount++;
            }
        }

        // Расчёт результата в процентах
        int score = correctCount * 100 / QUESTION_COUNT;

        boolean passed = score >= passingScore;

        return new QuizResult(
            correctCount,
            QUESTION_COUNT,
            score,
            passed
        );
    }

    /**
     * Определяет лучший результат среди попыток.
     */
    public int getBestScore(List<Integer> scores) {

        if (scores == null) {
            throw new IllegalArgumentException(
                "Список результатов не передан"
            );
        }

        int bestScore = 0;

        for (Integer score : scores) {

            if (score == null || score < 0 || score > 100) {
                throw new IllegalArgumentException(
                    "Некорректный результат квиза"
                );
            }

            if (score > bestScore) {
                bestScore = score;
            }
        }

        return bestScore;
    }

    /**
     * Проверяет корректность переданных ответов.
     */
    private void validateAnswers(
            Map<Long, Long> correctAnswers,
            Map<Long, Long> studentAnswers
    ) {
        if (correctAnswers == null || studentAnswers == null) {
            throw new IllegalArgumentException(
                "Ответы не переданы"
            );
        }

        if (correctAnswers.size() != QUESTION_COUNT) {
            throw new IllegalArgumentException(
                "Квиз должен содержать пять вопросов"
            );
        }

        if (studentAnswers.size() != QUESTION_COUNT) {
            throw new IllegalArgumentException(
                "Необходимо ответить на все вопросы"
            );
        }

        if (!correctAnswers.keySet().equals(studentAnswers.keySet())) {
            throw new IllegalArgumentException(
                "Переданы некорректные идентификаторы вопросов"
            );
        }

        for (Long questionId : correctAnswers.keySet()) {

            if (questionId == null ||
                correctAnswers.get(questionId) == null ||
                studentAnswers.get(questionId) == null) {

                throw new IllegalArgumentException(
                    "Обнаружен пустой вопрос или ответ"
                );
            }
        }
    }
}