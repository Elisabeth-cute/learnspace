from database import get_connection


def get_course_lessons(course_id):
    """Возвращает список уроков курса."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, title, position
                FROM lessons
                WHERE course_id = %s
                ORDER BY position
                """,
                (course_id,)
            )

            lessons = cursor.fetchall()

    return lessons


def get_lesson_by_id(lesson_id):
    """Возвращает информацию об уроке и соседних уроках."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    l.id,
                    l.course_id,
                    l.title,
                    l.content,
                    l.image_path,
                    l.position,
                    c.teacher_id,
                    c.title AS course_title,

                    (
                        SELECT id
                        FROM lessons
                        WHERE course_id = l.course_id
                          AND position < l.position
                        ORDER BY position DESC
                        LIMIT 1
                    ) AS previous_lesson_id,

                    (
                        SELECT id
                        FROM lessons
                        WHERE course_id = l.course_id
                          AND position > l.position
                        ORDER BY position
                        LIMIT 1
                    ) AS next_lesson_id

                FROM lessons l
                JOIN courses c ON l.course_id = c.id
                WHERE l.id = %s
                """,
                (lesson_id,)
            )

            lesson = cursor.fetchone()

    return lesson


def validate_lesson(title, content):
    """Проверяет введённые данные урока."""

    if not title:
        return "Введите название урока"

    if len(title) > 200:
        return "Название не должно превышать 200 символов"

    if not content:
        return "Введите содержание урока"

    if len(content) > 50000:
        return "Содержание не должно превышать 50 000 символов"

    return None


def create_lesson(course_id, title, content, image_path):
    """Создаёт урок с автоматической нумерацией."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # Блокировка курса на время вычисления позиции
            cursor.execute(
                """
                SELECT id
                FROM courses
                WHERE id = %s
                FOR UPDATE
                """,
                (course_id,)
            )

            cursor.execute(
                """
                SELECT COALESCE(MAX(position), 0) + 1 AS next_position
                FROM lessons
                WHERE course_id = %s
                """,
                (course_id,)
            )

            position = cursor.fetchone()["next_position"]

            cursor.execute(
                """
                INSERT INTO lessons (
                    course_id,
                    title,
                    content,
                    image_path,
                    position
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (course_id, title, content, image_path, position)
            )

            lesson = cursor.fetchone()

    return lesson["id"]


def update_lesson(lesson_id, title, content, image_path):
    """Обновляет содержание урока."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE lessons
                SET title = %s,
                    content = %s,
                    image_path = %s
                WHERE id = %s
                """,
                (title, content, image_path, lesson_id)
            )

            updated = cursor.rowcount

    return updated == 1


def delete_lesson(lesson_id, course_id):
    """Удаляет урок и при необходимости скрывает курс."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT id
                FROM courses
                WHERE id = %s
                FOR UPDATE
                """,
                (course_id,)
            )

            cursor.execute(
                """
                DELETE FROM lessons
                WHERE id = %s
                  AND course_id = %s
                RETURNING image_path
                """,
                (lesson_id, course_id)
            )

            deleted_lesson = cursor.fetchone()

            if deleted_lesson is None:
                return None

            # Проверка наличия оставшихся уроков
            cursor.execute(
                """
                SELECT COUNT(*) AS total
                FROM lessons
                WHERE course_id = %s
                """,
                (course_id,)
            )

            total = cursor.fetchone()["total"]

            # Курс без уроков автоматически становится черновиком
            if total == 0:
                cursor.execute(
                    """
                    UPDATE courses
                    SET is_published = FALSE
                    WHERE id = %s
                    """,
                    (course_id,)
                )

    return deleted_lesson

def complete_lesson(student_id, lesson_id):
    """Сохраняет информацию о прохождении урока."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO lesson_progress (
                    student_id,
                    lesson_id
                )
                VALUES (%s, %s)
                ON CONFLICT (student_id, lesson_id)
                DO NOTHING
                RETURNING id
                """,
                (student_id, lesson_id)
            )

            result = cursor.fetchone()

    return result is not None


def is_lesson_completed(student_id, lesson_id):
    """Проверяет, пройден ли урок студентом."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT EXISTS (
                    SELECT 1
                    FROM lesson_progress
                    WHERE student_id = %s
                      AND lesson_id = %s
                ) AS completed
                """,
                (student_id, lesson_id)
            )

            result = cursor.fetchone()

    return result["completed"]