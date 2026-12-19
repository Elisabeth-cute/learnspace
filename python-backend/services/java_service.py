import requests

import config


class JavaServiceError(Exception):
    """Ошибка взаимодействия с Java-сервисом."""


def send_request(endpoint, data):
    """Отправляет POST-запрос Java-сервису."""

    url = config.JAVA_SERVICE_URL + endpoint

    try:
        response = requests.post(
            url,
            json=data,
            timeout=config.JAVA_SERVICE_TIMEOUT
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.Timeout as error:
        raise JavaServiceError(
            "Превышено время ожидания ответа Java-сервиса"
        ) from error

    except requests.exceptions.ConnectionError as error:
        raise JavaServiceError(
            "Java-сервис временно недоступен"
        ) from error

    except requests.exceptions.RequestException as error:
        raise JavaServiceError(
            "Ошибка обработки запроса Java-сервисом"
        ) from error


def calculate_progress(
    completed_lessons,
    total_lessons,
    has_quiz,
    quiz_passed
):
    """Получает прогресс обучения и статус завершения курса."""

    data = {
        "completedLessons": completed_lessons,
        "totalLessons": total_lessons,
        "hasQuiz": has_quiz,
        "quizPassed": quiz_passed
    }

    return send_request("/api/progress/calculate", data)


def check_quiz(
    correct_answers,
    student_answers,
    passing_score,
    question_lessons=None
):
    """Проверяет ответы и получает рекомендации."""

    if question_lessons is None:
        question_lessons = {}

    data = {
        "correctAnswers": correct_answers,
        "studentAnswers": student_answers,
        "passingScore": passing_score,
        "questionLessons": question_lessons
    }

    return send_request("/api/quizzes/check", data)


def get_best_score(scores):
    """Получает лучший результат прохождения квиза."""

    result = send_request("/api/quizzes/best-score", scores)

    return result["bestScore"]

def calculate_streak(activity_dates):
    """Получает показатели серии обучения от Java-сервиса."""

    data = {
        "activityDates": activity_dates
    }

    return send_request(
        "/api/streak/calculate",
        data
    )