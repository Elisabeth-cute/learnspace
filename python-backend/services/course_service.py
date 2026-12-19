from database import get_connection


def get_published_courses(search=""):
    """Возвращает опубликованные курсы с учётом поиска."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    c.id,
                    c.title,
                    c.description,
                    c.created_at,
                    u.full_name AS teacher_name,
                    COUNT(l.id) AS lesson_count
                FROM courses c
                JOIN users u ON c.teacher_id = u.id
                LEFT JOIN lessons l ON c.id = l.course_id
                WHERE c.is_published = TRUE
                  AND STRPOS(LOWER(c.title), LOWER(%s)) > 0
                GROUP BY c.id, u.full_name
                ORDER BY c.created_at DESC, c.id DESC
                """,
                (search,)
            )

            courses = cursor.fetchall()

    return courses


def get_teacher_courses(teacher_id):
    """Возвращает курсы конкретного преподавателя."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    c.id,
                    c.title,
                    c.description,
                    c.is_published,
                    c.created_at,
                    COUNT(l.id) AS lesson_count
                FROM courses c
                LEFT JOIN lessons l ON c.id = l.course_id
                WHERE c.teacher_id = %s
                GROUP BY c.id
                ORDER BY c.created_at DESC, c.id DESC
                """,
                (teacher_id,)
            )

            courses = cursor.fetchall()

    return courses


def get_course_by_id(course_id):
    """Возвращает информацию о курсе."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    c.id,
                    c.teacher_id,
                    c.title,
                    c.description,
                    c.is_published,
                    c.created_at,
                    u.full_name AS teacher_name,
                    COUNT(l.id) AS lesson_count
                FROM courses c
                JOIN users u ON c.teacher_id = u.id
                LEFT JOIN lessons l ON c.id = l.course_id
                WHERE c.id = %s
                GROUP BY c.id, u.full_name
                """,
                (course_id,)
            )

            course = cursor.fetchone()

    return course


def validate_course(title, description):
    """Проверяет корректность данных курса."""

    if not title:
        return "Введите название курса"

    if len(title) > 200:
        return "Название не должно превышать 200 символов"

    if not description:
        return "Введите описание курса"

    if len(description) > 3000:
        return "Описание не должно превышать 3000 символов"

    return None


def create_course(teacher_id, title, description):
    """Создаёт новый курс в статусе черновика."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO courses (
                    teacher_id,
                    title,
                    description
                )
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (teacher_id, title, description)
            )

            course = cursor.fetchone()

    return course["id"]


def update_course(course_id, teacher_id, title, description):
    """Обновляет данные собственного курса преподавателя."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE courses
                SET title = %s,
                    description = %s
                WHERE id = %s
                  AND teacher_id = %s
                """,
                (title, description, course_id, teacher_id)
            )

            updated = cursor.rowcount

    return updated == 1


def delete_course(course_id, teacher_id):
    """Удаляет собственный курс преподавателя."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM courses
                WHERE id = %s
                  AND teacher_id = %s
                """,
                (course_id, teacher_id)
            )

            deleted = cursor.rowcount

    return deleted == 1


def publish_course(course_id, teacher_id):
    """Публикует курс при наличии хотя бы одного урока."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE courses
                SET is_published = TRUE
                WHERE id = %s
                  AND teacher_id = %s
                  AND EXISTS (
                      SELECT 1
                      FROM lessons
                      WHERE course_id = courses.id
                  )
                RETURNING id
                """,
                (course_id, teacher_id)
            )

            course = cursor.fetchone()

    if course is None:
        return False

    return True


def unpublish_course(course_id, teacher_id):
    """Возвращает курс в статус черновика."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE courses
                SET is_published = FALSE
                WHERE id = %s
                  AND teacher_id = %s
                """,
                (course_id, teacher_id)
            )

            updated = cursor.rowcount

    return updated == 1