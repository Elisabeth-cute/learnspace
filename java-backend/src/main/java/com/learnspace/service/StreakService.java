package com.learnspace.service;

import com.learnspace.dto.StreakResult;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.TreeSet;

/**
 * Сервис расчёта непрерывной серии обучения.
 */
public class StreakService {

    /**
     * Рассчитывает показатели учебной активности.
     */
    public StreakResult calculateStreak(
            List<LocalDate> activityDates,
            LocalDate today
    ) {
        if (activityDates == null || today == null) {
            throw new IllegalArgumentException(
                "Необходимо передать даты активности"
            );
        }

        // Удаление повторяющихся дат и сортировка
        TreeSet<LocalDate> dates = new TreeSet<>();

        for (LocalDate date : activityDates) {

            if (date == null) {
                throw new IllegalArgumentException(
                    "Дата активности не может быть пустой"
                );
            }

            // Не учитываем будущие даты
            if (!date.isAfter(today)) {
                dates.add(date);
            }
        }

        int currentStreak = calculateCurrentStreak(
            dates,
            today
        );

        int bestStreak = calculateBestStreak(dates);

        boolean activeToday = dates.contains(today);

        List<Boolean> weekActivity = getWeekActivity(
            dates,
            today
        );

        int currentDay = today.getDayOfWeek().getValue();

        return new StreakResult(
            currentStreak,
            bestStreak,
            activeToday,
            weekActivity,
            currentDay
        );
    }

    /**
     * Определяет текущую непрерывную серию обучения.
     */
    private int calculateCurrentStreak(
            TreeSet<LocalDate> dates,
            LocalDate today
    ) {
        int streak = 0;

        LocalDate currentDate = today;

        // Если сегодня студент ещё не занимался,
        // сохраняем серию до конца текущего дня
        if (!dates.contains(today)) {
            currentDate = today.minusDays(1);
        }

        while (dates.contains(currentDate)) {

            streak++;

            currentDate = currentDate.minusDays(1);
        }

        return streak;
    }

    /**
     * Определяет максимальную серию за всё время.
     */
    private int calculateBestStreak(
            TreeSet<LocalDate> dates
    ) {
        int bestStreak = 0;
        int streak = 0;

        LocalDate previousDate = null;

        for (LocalDate date : dates) {

            if (previousDate != null &&
                date.equals(previousDate.plusDays(1))) {

                streak++;

            } else {

                streak = 1;
            }

            if (streak > bestStreak) {
                bestStreak = streak;
            }

            previousDate = date;
        }

        return bestStreak;
    }

    /**
     * Формирует календарь активности за текущую неделю.
     */
    private List<Boolean> getWeekActivity(
            TreeSet<LocalDate> dates,
            LocalDate today
    ) {
        List<Boolean> weekActivity = new ArrayList<>();

        int dayOfWeek = today.getDayOfWeek().getValue();

        // Определение даты понедельника
        LocalDate monday = today.minusDays(dayOfWeek - 1);

        for (int i = 0; i < 7; i++) {

            LocalDate date = monday.plusDays(i);

            weekActivity.add(dates.contains(date));
        }

        return weekActivity;
    }
}