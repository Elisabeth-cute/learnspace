import unittest

from unittest.mock import patch

import requests

import config

from services.java_service import (
    calculate_progress,
    get_best_score,
    JavaServiceError
)


class TestJavaService(unittest.TestCase):

    # Проверка отправки данных и получения прогресса
    @patch("services.java_service.requests.post")
    def test_calculate_progress(self, mock_post):

        mock_post.return_value.json.return_value = {
            "progress": 50,
            "completed": False
        }

        result = calculate_progress(
            1, 2, True, False
        )

        self.assertEqual(result["progress"], 50)
        self.assertFalse(result["completed"])

        mock_post.assert_called_once_with(
            config.JAVA_SERVICE_URL + "/api/progress/calculate",
            json={
                "completedLessons": 1,
                "totalLessons": 2,
                "hasQuiz": True,
                "quizPassed": False
            },
            timeout=config.JAVA_SERVICE_TIMEOUT
        )

    # Проверка получения лучшего результата
    @patch("services.java_service.requests.post")
    def test_best_score(self, mock_post):

        mock_post.return_value.json.return_value = {
            "bestScore": 100
        }

        result = get_best_score(
            [20, 60, 100, 80]
        )

        self.assertEqual(result, 100)

    # Проверка недоступности Java-сервиса
    @patch("services.java_service.requests.post")
    def test_connection_error(self, mock_post):

        mock_post.side_effect = requests.exceptions.ConnectionError()

        with self.assertRaisesRegex(
            JavaServiceError,
            "Java-сервис временно недоступен"
        ):

            calculate_progress(1, 2, True, False)

    # Проверка превышения времени ожидания
    @patch("services.java_service.requests.post")
    def test_timeout(self, mock_post):

        mock_post.side_effect = requests.exceptions.Timeout()

        with self.assertRaisesRegex(
            JavaServiceError,
            "Превышено время ожидания ответа Java-сервиса"
        ):

            calculate_progress(1, 2, True, False)


if __name__ == "__main__":
    unittest.main()