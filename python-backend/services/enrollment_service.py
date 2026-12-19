from database import get_connection


def enroll_student(student_id, course_id):
    """Записывает студента на опубликованный курс."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO enrollments (student_id, course_id)
                SELECT u.id, c.id
                FROM users u
                CROSS JOIN courses c
                WHERE u.id = %s
                  AND c.id = %s
                  AND u.role = 'student'
                  AND c.is_published = TRUE
                ON CONFLICT (student_id, course_id)
                DO NOTHING
                RETURNING id
                """,
                (student_id, course_id)
            )

            enrollment = cursor.fetchone()

    if enrollment is None:
        return False

    return True


def is_enrolled(student_id, course_id):
    """Проверяет наличие записи студента на курс."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT EXISTS (
                    SELECT 1
                    FROM enrollments
                    WHERE student_id = %s
                      AND course_id = %s
                ) AS enrolled
                """,
                (student_id, course_id)
            )

            result = cursor.fetchone()

    return result["enrolled"]


def get_student_courses(student_id):
    """Возвращает список доступных студенту курсов."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    c.id,
                    c.title,
                    c.description,
                    u.full_name AS teacher_name,
                    e.enrolled_at,
                    COUNT(l.id) AS lesson_count
                FROM enrollments e
                JOIN courses c ON e.course_id = c.id
                JOIN users u ON c.teacher_id = u.id
                LEFT JOIN lessons l ON l.course_id = c.id
                WHERE e.student_id = %s
                  AND c.is_published = TRUE
                GROUP BY c.id, u.full_name, e.enrolled_at
                ORDER BY e.enrolled_at DESC
                """,
                (student_id,)
            )

            courses = cursor.fetchall()

    return courses


def has_course_access(student_id, course_id):
    """Проверяет доступ студента к материалам курса."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT EXISTS (
                    SELECT 1
                    FROM enrollments e
                    JOIN courses c ON e.course_id = c.id
                    WHERE e.student_id = %s
                      AND e.course_id = %s
                      AND c.is_published = TRUE
                ) AS has_access
                """,
                (student_id, course_id)
            )

            result = cursor.fetchone()

    return result["has_access"]