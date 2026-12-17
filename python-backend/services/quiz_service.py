from database import get_connection


def get_quiz(course_id):
    """Получает информацию об итоговом квизе курса."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT id, title, course_id, passing_score
                FROM quizzes
                WHERE course_id = %s
                """,
                (course_id,)
            )

            quiz = cursor.fetchone()

    return quiz


def get_quiz_questions(quiz_id):
    """Получает вопросы квиза вместе с вариантами ответов."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    q.id,
                    q.question_text,
                    q.position AS question_position,
                    a.answer_text,
                    a.is_correct,
                    a.position AS answer_position
                FROM questions q
                JOIN answers a ON q.id = a.question_id
                WHERE q.quiz_id = %s
                ORDER BY q.position, a.position
                """,
                (quiz_id,)
            )

            rows = cursor.fetchall()

    questions = {}

    for row in rows:

        position = row["question_position"]

        if position not in questions:

            questions[position] = {
                "text": row["question_text"],
                "answers": {},
                "correct": None
            }

        answer_position = row["answer_position"]

        questions[position]["answers"][answer_position] = (
            row["answer_text"]
        )

        if row["is_correct"]:
            questions[position]["correct"] = answer_position

    return questions


def parse_quiz_form(form):
    """Проверяет данные формы и формирует список вопросов."""

    title = form.get("title", "").strip()

    if not title or len(title) > 200:
        raise ValueError("Введите корректное название квиза")

    questions = []

    for i in range(1, 6):

        question_text = form.get(f"question_{i}", "").strip()

        if not question_text:
            raise ValueError(f"Заполните вопрос №{i}")

        correct = form.get(f"correct_{i}", "")

        if correct not in ("1", "2", "3", "4"):
            raise ValueError(
                f"Выберите правильный ответ для вопроса №{i}"
            )

        answers = []

        for j in range(1, 5):

            answer_text = form.get(
                f"answer_{i}_{j}", ""
            ).strip()

            if not answer_text:
                raise ValueError(
                    f"Заполните все ответы на вопрос №{i}"
                )

            answers.append(answer_text)

        # Проверка повторяющихся вариантов ответа
        normalized_answers = set()

        for answer in answers:
            normalized_answers.add(answer.casefold())

        if len(normalized_answers) != 4:
            raise ValueError(
                f"В вопросе №{i} повторяются варианты ответов"
            )

        questions.append({
            "text": question_text,
            "answers": answers,
            "correct": int(correct)
        })

    return title, questions


def save_quiz(course_id, title, questions):
    """Создаёт или обновляет итоговый квиз."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # Создание квиза или обновление его названия
            cursor.execute(
                """
                INSERT INTO quizzes (course_id, title)
                VALUES (%s, %s)
                ON CONFLICT (course_id)
                DO UPDATE SET title = EXCLUDED.title
                RETURNING id
                """,
                (course_id, title)
            )

            quiz_id = cursor.fetchone()["id"]

            # Запрещаем изменение квиза с результатами студентов
            cursor.execute(
                """
                SELECT 1
                FROM quiz_attempts
                WHERE quiz_id = %s
                LIMIT 1
                """,
                (quiz_id,)
            )

            if cursor.fetchone() is not None:
                raise ValueError(
                    "Нельзя изменить квиз, который уже проходили студенты"
                )

            # Удаление старых вопросов при редактировании
            cursor.execute(
                """
                DELETE FROM questions
                WHERE quiz_id = %s
                """,
                (quiz_id,)
            )

            # Добавление вопросов
            for i, question in enumerate(questions, start=1):

                cursor.execute(
                    """
                    INSERT INTO questions (
                        quiz_id,
                        question_text,
                        position
                    )
                    VALUES (%s, %s, %s)
                    RETURNING id
                    """,
                    (quiz_id, question["text"], i)
                )

                question_id = cursor.fetchone()["id"]

                # Добавление вариантов ответов
                for j, answer in enumerate(
                    question["answers"], start=1
                ):

                    is_correct = j == question["correct"]

                    cursor.execute(
                        """
                        INSERT INTO answers (
                            question_id,
                            answer_text,
                            is_correct,
                            position
                        )
                        VALUES (%s, %s, %s, %s)
                        """,
                        (question_id, answer, is_correct, j)
                    )

    return quiz_id


def delete_quiz(course_id):
    """Удаляет квиз, если отсутствуют попытки прохождения."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT id
                FROM quizzes
                WHERE course_id = %s
                FOR UPDATE
                """,
                (course_id,)
            )

            quiz = cursor.fetchone()

            if quiz is None:
                return False

            cursor.execute(
                """
                DELETE FROM quizzes
                WHERE id = %s
                  AND NOT EXISTS (
                      SELECT 1
                      FROM quiz_attempts
                      WHERE quiz_id = quizzes.id
                  )
                """,
                (quiz["id"],)
            )

            deleted = cursor.rowcount

    return deleted == 1