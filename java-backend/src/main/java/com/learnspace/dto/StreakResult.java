package com.learnspace.dto;

import java.util.List;

/**
 * Результат расчёта серии учебной активности.
 */
public record StreakResult(
    int currentStreak,
    int bestStreak,
    boolean activeToday,
    List<Boolean> weekActivity,
    int currentDay
) {
}