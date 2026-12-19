package com.learnspace.service;

import com.learnspace.model.LearningActivity;
import com.learnspace.model.LessonActivity;
import com.learnspace.model.QuizActivity;

import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

class LearningServiceTest {

    private final LearningService service = new LearningService();

    // Поиск следующего непройденного урока
    @Test
    void testNextLesson() {

        LearningActivity firstLesson =
            new LessonActivity(1, "Введение в Python", true);

        LearningActivity secondLesson =
            new LessonActivity(2, "Типы данных", false);

        LearningActivity quiz =
            new QuizActivity(1, "Итоговый квиз", null, 80);

        List<LearningActivity> activities = List.of(
            firstLesson,
            secondLesson,
            quiz
        );

        LearningActivity result =
            service.findNextActivity(activities);

        assertSame(secondLesson, result);
    }

    // Переход к непройденному квизу
    @Test
    void testNextQuiz() {

        LearningActivity lesson =
            new LessonActivity(1, "Введение в Python", true);

        LearningActivity quiz =
            new QuizActivity(1, "Итоговый квиз", 60, 80);

        List<LearningActivity> activities = List.of(
            lesson,
            quiz
        );

        LearningActivity result =
            service.findNextActivity(activities);

        assertSame(quiz, result);
    }

    // Все учебные активности завершены
    @Test
    void testAllActivitiesCompleted() {

        LearningActivity lesson =
            new LessonActivity(1, "Введение в Python", true);

        LearningActivity quiz =
            new QuizActivity(1, "Итоговый квиз", 100, 80);

        List<LearningActivity> activities = List.of(
            lesson,
            quiz
        );

        LearningActivity result =
            service.findNextActivity(activities);

        assertNull(result);
    }
}