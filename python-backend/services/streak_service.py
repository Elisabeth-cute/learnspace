from database import get_connection

from services.java_service import calculate_streak


def get_activity_dates(student_id):
    """Получает уникальные даты учебной активности студента."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    (completed_at AT TIME ZONE 'Europe/Moscow')::date
                    AS activity_date
                FROM lesson_progress
                WHERE student_id = %s

                UNION

                SELECT
                    (attempted_at AT TIME ZONE 'Europe/Moscow')::date
                    AS activity_date
                FROM quiz_attempts
                WHERE student_id = %s

                ORDER BY activity_date
                """,
                (student_id, student_id)
            )

            rows = cursor.fetchall()

    activity_dates = []

    for row in rows:

        activity_dates.append(
            row["activity_date"].isoformat()
        )

    return activity_dates


def get_student_streak(student_id):
    """Получает информацию о серии обучения студента."""

    activity_dates = get_activity_dates(student_id)

    streak = calculate_streak(activity_dates)

    return streak