package com.learnspace.model;

/**
 * Учебная активность в виде итогового квиза.
 */
public class QuizActivity extends LearningActivity {

    private final Integer bestScore;
    private final int passingScore;

    public QuizActivity(
            long id,
            String title,
            Integer bestScore,
            int passingScore
    ) {
        super(id, title);

        if (bestScore != null &&
            (bestScore < 0 || bestScore > 100)) {

            throw new IllegalArgumentException(
                "Некорректный результат квиза"
            );
        }

        if (passingScore < 0 || passingScore > 100) {
            throw new IllegalArgumentException(
                "Некорректный проходной балл"
            );
        }

        this.bestScore = bestScore;
        this.passingScore = passingScore;
    }

    public Integer getBestScore() {
        return bestScore;
    }

    public int getPassingScore() {
        return passingScore;
    }

    @Override
    public boolean isCompleted() {

        if (bestScore == null) {
            return false;
        }

        return bestScore >= passingScore;
    }
}