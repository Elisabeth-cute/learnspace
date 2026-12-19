import unittest

from services.course_service import validate_course


class TestCourseService(unittest.TestCase):

    # Проверка корректных данных курса
    def test_valid_course(self):

        result = validate_course(
            "Основы Python",
            "Курс для начинающих разработчиков"
        )

        self.assertIsNone(result)

    # Проверка отсутствия названия
    def test_empty_title(self):

        result = validate_course(
            "",
            "Описание курса"
        )

        self.assertEqual(
            result,
            "Введите название курса"
        )

    # Проверка превышения длины названия
    def test_long_title(self):

        result = validate_course(
            "А" * 201,
            "Описание курса"
        )

        self.assertEqual(
            result,
            "Название не должно превышать 200 символов"
        )

    # Проверка отсутствия описания
    def test_empty_description(self):

        result = validate_course(
            "Основы Python",
            ""
        )

        self.assertEqual(
            result,
            "Введите описание курса"
        )

    # Проверка превышения длины описания
    def test_long_description(self):

        result = validate_course(
            "Основы Python",
            "А" * 3001
        )

        self.assertEqual(
            result,
            "Описание не должно превышать 3000 символов"
        )

    # Проверка максимально допустимой длины полей
    def test_maximum_length(self):

        result = validate_course(
            "А" * 200,
            "А" * 3000
        )

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()