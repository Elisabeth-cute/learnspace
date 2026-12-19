package com.learnspace.service;

import com.learnspace.dto.StreakResult;

import org.junit.jupiter.api.Test;

import java.time.LocalDate;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Модульные тесты сервиса расчёта серии обучения.
 */
class StreakServiceTest {

    private final StreakService service = new StreakService();

    private final LocalDate today = LocalDate.of(2026, 12, 19);

    /**
     * Проверка отсутствия учебной активности.
     */
    @Test
    void emptyActivity() {

        StreakResult result = service.calculateStreak(
            List.of(),
            today
        );

        assertEquals(0, result.currentStreak());
        assertEquals(0, result.bestStreak());
        assertFalse(result.activeToday());
    }

    /**
     * Проверка последовательных дней обучения.
     */
    @Test
    void consecutiveDays() {

        StreakResult result = service.calculateStreak(
            List.of(
                today.minusDays(2),
                today.minusDays(1),
                today
            ),
            today
        );

        assertEquals(3, result.currentStreak());
        assertEquals(3, result.bestStreak());
        assertTrue(result.activeToday());
    }

    /**
     * Сохранение серии до окончания текущего дня.
     */
    @Test
    void activityYesterday() {

        StreakResult result = service.calculateStreak(
            List.of(
                today.minusDays(2),
                today.minusDays(1)
            ),
            today
        );

        assertEquals(2, result.currentStreak());
        assertFalse(result.activeToday());
    }

    /**
     * Сброс серии после пропущенного дня.
     */
    @Test
    void missedDay() {

        StreakResult result = service.calculateStreak(
            List.of(
                today.minusDays(3),
                today.minusDays(2)
            ),
            today
        );

        assertEquals(0, result.currentStreak());
        assertEquals(2, result.bestStreak());
    }

    /**
     * Несколько действий за день считаются одним днём.
     */
    @Test
    void duplicateDates() {

        StreakResult result = service.calculateStreak(
            List.of(today, today, today),
            today
        );

        assertEquals(1, result.currentStreak());
        assertEquals(1, result.bestStreak());
    }

    /**
     * Проверка сохранения максимальной серии.
     */
    @Test
    void bestStreak() {

        StreakResult result = service.calculateStreak(
            List.of(
                today.minusDays(7),
                today.minusDays(6),
                today.minusDays(5),
                today.minusDays(4),
                today.minusDays(1),
                today
            ),
            today
        );

        assertEquals(2, result.currentStreak());
        assertEquals(4, result.bestStreak());
    }

    /**
     * Проверка календаря активности с понедельника
     * по воскресенье.
     */
    @Test
    void weeklyActivity() {

        StreakResult result = service.calculateStreak(
            List.of(
                LocalDate.of(2026, 12, 14),
                LocalDate.of(2026, 12, 16),
                LocalDate.of(2026, 12, 19)
            ),
            today
        );

        assertEquals(
            List.of(true, false, true, false, false, true, false),
            result.weekActivity()
        );

        assertEquals(6, result.currentDay());
    }

    /**
     * Проверка игнорирования будущих дат.
     */
    @Test
    void futureDates() {

        StreakResult result = service.calculateStreak(
            List.of(
                today,
                today.plusDays(1)
            ),
            today
        );

        assertEquals(1, result.currentStreak());
        assertEquals(1, result.bestStreak());
    }

    /**
     * Проверка обработки отсутствующего списка дат.
     */
    @Test
    void nullActivityDates() {

        assertThrows(
            IllegalArgumentException.class,
            () -> service.calculateStreak(null, today)
        );
    }

    /**
     * Проверка перехода между календарными годами.
     */
    @Test
    void newYearTransition() {

        StreakResult result = service.calculateStreak(
            List.of(
                LocalDate.of(2026, 12, 30),
                LocalDate.of(2026, 12, 31),
                LocalDate.of(2027, 1, 1)
            ),
            LocalDate.of(2027, 1, 1)
        );

        assertEquals(3, result.currentStreak());
        assertEquals(3, result.bestStreak());
    }
}