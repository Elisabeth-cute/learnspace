package com.learnspace.model;

/**
 * Учебная активность в виде урока.
 */
public class LessonActivity extends LearningActivity {

    private final boolean completed;

    public LessonActivity(
            long id,
            String title,
            boolean completed
    ) {
        super(id, title);

        this.completed = completed;
    }

    @Override
    public boolean isCompleted() {
        return completed;
    }
}