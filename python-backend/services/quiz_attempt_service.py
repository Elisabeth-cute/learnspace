from database import get_connection

from services.java_service import check_quiz


def get_student_questions(quiz_id):
    """Получает вопросы квиза без указания правильных ответов."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    q.id AS question_id,
                    q.question_text,
                    q.position,
                    a.id AS answer_id,
                    a.answer_text
                FROM questions q
                JOIN answers a ON a.question_id = q.id
                WHERE q.quiz_id = %s
                ORDER BY q.position, a.position
                """,
                (quiz_id,)
            )

            rows = cursor.fetchall()

    questions = {}

    for row in rows:

        question_id = row["question_id"]

        if question_id not in questions:

            questions[question_id] = {
                "id": question_id,
                "text": row["question_text"],
                "position": row["position"],
                "answers": []
            }

        questions[question_id]["answers"].append({
            "id": row["answer_id"],
            "text": row["answer_text"]
        })

    return list(questions.values())


def get_correct_answers(quiz_id):
    """Получает правильные ответы для проверки квиза."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    q.id AS question_id,
                    a.id AS answer_id
                FROM questions q
                JOIN answers a ON a.question_id = q.id
                WHERE q.quiz_id = %s
                  AND a.is_correct = TRUE
                """,
                (quiz_id,)
            )

            rows = cursor.fetchall()

    correct_answers = {}

    for row in rows:
        correct_answers[row["question_id"]] = row["answer_id"]

    return correct_answers


def get_question_lessons(quiz_id):
    """Получает связи вопросов с уроками курса."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    q.id AS question_id,
                    q.lesson_id
                FROM questions q
                JOIN quizzes quiz ON quiz.id = q.quiz_id
                JOIN lessons l ON l.id = q.lesson_id
                WHERE q.quiz_id = %s
                  AND l.course_id = quiz.course_id
                ORDER BY q.position
                """,
                (quiz_id,)
            )

            rows = cursor.fetchall()

    question_lessons = {}

    for row in rows:
        question_lessons[row["question_id"]] = row["lesson_id"]

    return question_lessons


def parse_student_answers(form, questions):
    """Проверяет ответы, полученные от студента."""

    student_answers = {}

    for question in questions:

        question_id = question["id"]

        values = form.getlist(f"question_{question_id}")

        if len(values) != 1:
            raise ValueError(
                "Необходимо выбрать один ответ на каждый вопрос"
            )

        try:
            answer_id = int(values[0])

        except ValueError:
            raise ValueError("Некорректный вариант ответа")

        # Проверка принадлежности ответа вопросу
        allowed_answers = []

        for answer in question["answers"]:
            allowed_answers.append(answer["id"])

        if answer_id not in allowed_answers:
            raise ValueError(
                "Выбран недопустимый вариант ответа"
            )

        student_answers[question_id] = answer_id

    return student_answers


def submit_quiz(student_id, quiz, questions, form):
    """Проверяет квиз и сохраняет результаты и рекомендации."""

    if len(questions) != 5:
        raise ValueError("Квиз должен содержать пять вопросов")

    student_answers = parse_student_answers(form, questions)

    correct_answers = get_correct_answers(quiz["id"])

    question_lessons = get_question_lessons(quiz["id"])

    # Проверка ответов и формирование рекомендаций
    result = check_quiz(
        correct_answers,
        student_answers,
        quiz["passing_score"],
        question_lessons
    )

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT id
                FROM quizzes
                WHERE id = %s
                FOR UPDATE
                """,
                (quiz["id"],)
            )

            if cursor.fetchone() is None:
                raise ValueError("Квиз больше недоступен")

            # Проверка актуальности вопросов
            cursor.execute(
                """
                SELECT id
                FROM questions
                WHERE quiz_id = %s
                """,
                (quiz["id"],)
            )

            current_ids = set()

            for row in cursor.fetchall():
                current_ids.add(row["id"])

            if current_ids != set(student_answers):
                raise ValueError(
                    "Квиз был изменён. Обновите страницу"
                )

            # Сохранение попытки прохождения
            cursor.execute(
                """
                INSERT INTO quiz_attempts (
                    student_id,
                    quiz_id,
                    correct_answers,
                    score,
                    passed
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    student_id,
                    quiz["id"],
                    result["correctAnswers"],
                    result["score"],
                    result["passed"]
                )
            )

            attempt_id = cursor.fetchone()["id"]

            # Сохранение рекомендаций для конкретной попытки
            for lesson_id in result["recommendations"]:

                cursor.execute(
                    """
                    INSERT INTO recommendations (
                        attempt_id,
                        lesson_id
                    )
                    SELECT %s, id
                    FROM lessons
                    WHERE id = %s
                      AND course_id = %s
                    ON CONFLICT (attempt_id, lesson_id)
                    DO NOTHING
                    """,
                    (
                        attempt_id,
                        lesson_id,
                        quiz["course_id"]
                    )
                )

    return attempt_id


def get_attempt_by_id(attempt_id, student_id):
    """Получает результат конкретной попытки студента."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    qa.id,
                    qa.quiz_id,
                    qa.correct_answers,
                    qa.score,
                    qa.passed,
                    qa.attempted_at,
                    q.title AS quiz_title,
                    q.passing_score,
                    q.course_id,
                    c.title AS course_title
                FROM quiz_attempts qa
                JOIN quizzes q ON qa.quiz_id = q.id
                JOIN courses c ON q.course_id = c.id
                WHERE qa.id = %s
                  AND qa.student_id = %s
                """,
                (attempt_id, student_id)
            )

            attempt = cursor.fetchone()

    return attempt


def get_attempt_scores(student_id, quiz_id):
    """Возвращает результаты всех попыток студента."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT score
                FROM quiz_attempts
                WHERE student_id = %s
                  AND quiz_id = %s
                ORDER BY attempted_at DESC
                """,
                (student_id, quiz_id)
            )

            rows = cursor.fetchall()

    scores = []

    for row in rows:
        scores.append(row["score"])

    return scores


def get_recommendations(attempt_id, student_id):
    """Возвращает рекомендованные уроки для попытки студента."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    l.id,
                    l.title,
                    l.position
                FROM recommendations r
                JOIN lessons l ON l.id = r.lesson_id
                JOIN quiz_attempts qa ON qa.id = r.attempt_id
                JOIN quizzes q ON q.id = qa.quiz_id
                WHERE r.attempt_id = %s
                  AND qa.student_id = %s
                  AND l.course_id = q.course_id
                ORDER BY l.position
                """,
                (attempt_id, student_id)
            )

            recommendations = cursor.fetchall()

    return recommendations