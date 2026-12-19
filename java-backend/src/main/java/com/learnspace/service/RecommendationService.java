package com.learnspace.service;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Сервис формирования индивидуальных рекомендаций.
 */
public class RecommendationService {

    /**
     * Определяет уроки, которые необходимо повторить.
     */
    public List<Long> generateRecommendations(
            Map<Long, Long> correctAnswers,
            Map<Long, Long> studentAnswers,
            Map<Long, Long> questionLessons
    ) {
        if (correctAnswers == null ||
            studentAnswers == null ||
            questionLessons == null) {

            throw new IllegalArgumentException(
                "Недостаточно данных для формирования рекомендаций"
            );
        }

        if (!correctAnswers.keySet().equals(studentAnswers.keySet())) {
            throw new IllegalArgumentException(
                "Идентификаторы вопросов не совпадают"
            );
        }

        Set<Long> recommendedLessons = new LinkedHashSet<>();

        for (Long questionId : correctAnswers.keySet()) {

            Long correctAnswer = correctAnswers.get(questionId);
            Long studentAnswer = studentAnswers.get(questionId);

            if (correctAnswer == null || studentAnswer == null) {
                throw new IllegalArgumentException(
                    "Не указан вариант ответа"
                );
            }

            // Определение неправильно выполненных заданий
            if (!correctAnswer.equals(studentAnswer)) {

                Long lessonId = questionLessons.get(questionId);

                // Добавление связанного урока без повторений
                if (lessonId != null) {
                    recommendedLessons.add(lessonId);
                }
            }
        }

        return new ArrayList<>(recommendedLessons);
    }
}