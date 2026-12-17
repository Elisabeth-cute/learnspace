package com.learnspace.service;

/**
 * Реализация алгоритмов расчёта прогресса обучения.
 */
public class CourseProgressCalculator implements ProgressCalculator {

    @Override
    public int calculateProgress(
        int completedLessons,
        int totalLessons
    ) {
        validateLessonCount(completedLessons, totalLessons);

        if (totalLessons == 0) {
            return 0;
        }

        return (int) (completedLessons * 100L / totalLessons);
    }

    @Override
    public boolean isCourseCompleted(
        int completedLessons,
        int totalLessons,
        boolean hasQuiz,
        boolean quizPassed
    ) {
        validateLessonCount(completedLessons, totalLessons);

        if (totalLessons == 0) {
            return false;
        }

        if (completedLessons < totalLessons) {
            return false;
        }

        if (hasQuiz && !quizPassed) {
            return false;
        }

        return true;
    }

    /**
     * Проверяет корректность количества уроков.
     */
    private void validateLessonCount(
        int completedLessons,
        int totalLessons
    ) {
        if (completedLessons < 0 || totalLessons < 0) {
            throw new IllegalArgumentException(
                "Количество уроков не может быть отрицательным"
            );
        }

        if (completedLessons > totalLessons) {
            throw new IllegalArgumentException(
                "Количество пройденных уроков превышает общее количество"
            );
        }
    }
}