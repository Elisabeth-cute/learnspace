package com.learnspace.model;

/**
 * Абстрактная учебная активность.
 */
public abstract class LearningActivity {

    private final long id;
    private final String title;

    protected LearningActivity(long id, String title) {

        if (id <= 0) {
            throw new IllegalArgumentException(
                "Некорректный идентификатор"
            );
        }

        if (title == null || title.isBlank()) {
            throw new IllegalArgumentException(
                "Название не может быть пустым"
            );
        }

        this.id = id;
        this.title = title;
    }

    public long getId() {
        return id;
    }

    public String getTitle() {
        return title;
    }

    /**
     * Определяет завершённость учебной активности.
     */
    public abstract boolean isCompleted();
}