package com.learnspace.service;

/**
 * Интерфейс расчёта прогресса обучения.
 */
public interface ProgressCalculator {

    int calculateProgress(int completedLessons, int totalLessons);

    boolean isCourseCompleted(
        int completedLessons,
        int totalLessons,
        boolean hasQuiz,
        boolean quizPassed
    );
}