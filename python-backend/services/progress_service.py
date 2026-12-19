from database import get_connection

from services.java_service import (
    calculate_progress,
    JavaServiceError
)


def get_course_progress(student_id, course_id):
    """Получает информацию о прогрессе студента на курсе."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # Получение уроков и отметок об их прохождении
            cursor.execute(
                """
                SELECT
                    l.id,
                    l.position,
                    lp.completed_at IS NOT NULL AS completed
                FROM lessons l
                LEFT JOIN lesson_progress lp
                    ON lp.lesson_id = l.id
                    AND lp.student_id = %s
                WHERE l.course_id = %s
                ORDER BY l.position
                """,
                (student_id, course_id)
            )

            lessons = cursor.fetchall()

            # Проверка наличия квиза и успешных попыток
            cursor.execute(
                """
                SELECT
                    q.id,
                    EXISTS (
                        SELECT 1
                        FROM quiz_attempts qa
                        WHERE qa.quiz_id = q.id
                          AND qa.student_id = %s
                          AND qa.passed = TRUE
                    ) AS passed
                FROM quizzes q
                WHERE q.course_id = %s
                """,
                (student_id, course_id)
            )

            quiz = cursor.fetchone()

    completed_ids = []
    next_lesson_id = None

    # Определение пройденных уроков
    for lesson in lessons:

        if lesson["completed"]:
            completed_ids.append(lesson["id"])

        elif next_lesson_id is None:
            next_lesson_id = lesson["id"]

    total_lessons = len(lessons)
    completed_lessons = len(completed_ids)

    has_quiz = quiz is not None
    quiz_passed = False

    if has_quiz:
        quiz_passed = quiz["passed"]

    # Расчёт прогресса через Java-сервис
    try:
        result = calculate_progress(
            completed_lessons,
            total_lessons,
            has_quiz,
            quiz_passed
        )

        progress = result["progress"]
        completed = result["completed"]

    except JavaServiceError:
        progress = None
        completed = None

    return {
        "progress": progress,
        "completed": completed,
        "total_lessons": total_lessons,
        "completed_lessons": completed_lessons,
        "completed_ids": completed_ids,
        "next_lesson_id": next_lesson_id,
        "has_quiz": has_quiz,
        "quiz_passed": quiz_passed
    }