import unittest

from werkzeug.datastructures import MultiDict

from services.quiz_attempt_service import parse_student_answers


class TestQuizService(unittest.TestCase):

    def setUp(self):
        """Подготавливает данные перед каждым тестом."""

        self.questions = [
            {
                "id": 1,
                "answers": [
                    {"id": 1},
                    {"id": 2},
                    {"id": 3},
                    {"id": 4}
                ]
            },
            {
                "id": 2,
                "answers": [
                    {"id": 5},
                    {"id": 6},
                    {"id": 7},
                    {"id": 8}
                ]
            }
        ]

    # Проверка корректных ответов
    def test_valid_answers(self):

        form = MultiDict([
            ("question_1", "2"),
            ("question_2", "7")
        ])

        result = parse_student_answers(
            form,
            self.questions
        )

        self.assertEqual(result, {1: 2, 2: 7})

    # Проверка пропущенного вопроса
    def test_missing_answer(self):

        form = MultiDict([
            ("question_1", "2")
        ])

        with self.assertRaises(ValueError):

            parse_student_answers(
                form,
                self.questions
            )

    # Проверка нескольких ответов на один вопрос
    def test_multiple_answers(self):

        form = MultiDict([
            ("question_1", "2"),
            ("question_1", "3"),
            ("question_2", "7")
        ])

        with self.assertRaises(ValueError):

            parse_student_answers(
                form,
                self.questions
            )

    # Проверка ответа от другого вопроса
    def test_wrong_question_answer(self):

        form = MultiDict([
            ("question_1", "7"),
            ("question_2", "6")
        ])

        with self.assertRaises(ValueError):

            parse_student_answers(
                form,
                self.questions
            )

    # Проверка некорректного идентификатора ответа
    def test_invalid_answer_format(self):

        form = MultiDict([
            ("question_1", "abc"),
            ("question_2", "7")
        ])

        with self.assertRaises(ValueError):

            parse_student_answers(
                form,
                self.questions
            )


if __name__ == "__main__":
    unittest.main()