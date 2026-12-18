package com.learnspace.service;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class CourseProgressCalculatorTest {

    private final ProgressCalculator calculator =
        new CourseProgressCalculator();

    // Проверка частичного прохождения курса
    @Test
    void testPartialProgress() {

        int result = calculator.calculateProgress(3, 5);

        assertEquals(60, result);
    }

    // Проверка полного прохождения курса
    @Test
    void testFullProgress() {

        int result = calculator.calculateProgress(5, 5);

        assertEquals(100, result);
    }

    // Проверка курса без уроков
    @Test
    void testEmptyCourse() {

        int result = calculator.calculateProgress(0, 0);

        assertEquals(0, result);
    }

    // Проверка некорректного количества уроков
    @Test
    void testInvalidLessonCount() {

        assertThrows(
            IllegalArgumentException.class,
            () -> calculator.calculateProgress(6, 5)
        );
    }

    // Проверка завершения курса без квиза
    @Test
    void testCompletedCourseWithoutQuiz() {

        boolean result = calculator.isCourseCompleted(
            5, 5, false, false
        );

        assertTrue(result);
    }

    // Проверка курса с непройденным квизом
    @Test
    void testCourseWithFailedQuiz() {

        boolean result = calculator.isCourseCompleted(
            5, 5, true, false
        );

        assertFalse(result);
    }

    // Проверка успешного завершения курса с квизом
    @Test
    void testCompletedCourseWithQuiz() {

        boolean result = calculator.isCourseCompleted(
            5, 5, true, true
        );

        assertTrue(result);
    }
}