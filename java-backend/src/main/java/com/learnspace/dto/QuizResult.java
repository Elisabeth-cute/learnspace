package com.learnspace.dto;

/**
 * Результат прохождения итогового квиза.
 */
public class QuizResult {

    private final int correctAnswers;
    private final int totalQuestions;
    private final int score;
    private final boolean passed;

    public QuizResult(
            int correctAnswers,
            int totalQuestions,
            int score,
            boolean passed
    ) {
        this.correctAnswers = correctAnswers;
        this.totalQuestions = totalQuestions;
        this.score = score;
        this.passed = passed;
    }

    public int getCorrectAnswers() {
        return correctAnswers;
    }

    public int getTotalQuestions() {
        return totalQuestions;
    }

    public int getScore() {
        return score;
    }

    public boolean isPassed() {
        return passed;
    }
}