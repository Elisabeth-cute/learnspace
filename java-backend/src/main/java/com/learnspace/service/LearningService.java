package com.learnspace.service;

import com.learnspace.model.LearningActivity;

import java.util.List;

/**
 * Сервис обработки учебных активностей.
 */
public class LearningService {

    /**
     * Находит первую незавершённую активность.
     */
    public LearningActivity findNextActivity(
            List<LearningActivity> activities
    ) {
        if (activities == null) {
            throw new IllegalArgumentException(
                "Список учебных активностей не передан"
            );
        }

        for (LearningActivity activity : activities) {

            if (!activity.isCompleted()) {
                return activity;
            }
        }

        return null;
    }
}