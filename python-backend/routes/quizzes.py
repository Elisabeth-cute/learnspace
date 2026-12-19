from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort,
    g
)

from routes.auth import role_required
from routes.courses import get_owned_course

from services.course_service import get_course_by_id
from services.enrollment_service import has_course_access
from services.progress_service import get_course_progress
from services.lesson_service import get_course_lessons

from services.java_service import (
    get_best_score,
    JavaServiceError
)

from services.quiz_service import (
    get_quiz,
    get_quiz_questions,
    parse_quiz_form,
    parse_lesson_links,
    update_quiz_lessons,
    save_quiz,
    delete_quiz
)

from services.quiz_attempt_service import (
    get_student_questions,
    submit_quiz,
    get_attempt_by_id,
    get_attempt_scores,
    get_recommendations
)


quizzes_bp = Blueprint("quizzes", __name__)


@quizzes_bp.route(
    "/courses/<int:course_id>/quiz/manage",
    methods=["GET", "POST"]
)
@role_required("teacher")
def manage(course_id):
    """Создаёт или редактирует итоговый квиз."""

    course = get_owned_course(course_id)

    quiz = get_quiz(course_id)

    # Получение уроков для формирования рекомендаций
    lessons = get_course_lessons(course_id)

    questions = {}

    has_attempts = False

    if quiz is not None:

        questions = get_quiz_questions(quiz["id"])

        has_attempts = quiz["has_attempts"]

    if request.method == "POST":

        try:

            # После прохождения квиза разрешаем
            # изменять только привязки вопросов к урокам
            if has_attempts:

                lesson_ids = parse_lesson_links(request.form)

                update_quiz_lessons(
                    course_id,
                    quiz["id"],
                    lesson_ids
                )

            else:

                title, quiz_questions = parse_quiz_form(
                    request.form
                )

                save_quiz(
                    course_id,
                    title,
                    quiz_questions
                )

        except ValueError as error:
            flash(str(error), "error")

        else:

            if quiz is None:
                flash(
                    "Квиз успешно создан",
                    "success"
                )

            elif has_attempts:
                flash(
                    "Привязки вопросов к урокам обновлены",
                    "success"
                )

            else:
                flash(
                    "Квиз успешно обновлён",
                    "success"
                )

            return redirect(
                url_for(
                    "courses.details",
                    course_id=course_id
                )
            )

    return render_template(
        "quizzes/create.html",
        course=course,
        quiz=quiz,
        questions=questions,
        lessons=lessons,
        has_attempts=has_attempts
    )


@quizzes_bp.route(
    "/courses/<int:course_id>/quiz/delete",
    methods=["POST"]
)
@role_required("teacher")
def delete(course_id):
    """Удаляет итоговый квиз курса."""

    get_owned_course(course_id)

    deleted = delete_quiz(course_id)

    if deleted:
        flash("Квиз успешно удалён", "success")

    else:
        flash(
            "Квиз отсутствует или уже содержит результаты студентов",
            "error"
        )

    return redirect(
        url_for("courses.details", course_id=course_id)
    )


@quizzes_bp.route(
    "/courses/<int:course_id>/quiz/take",
    methods=["GET", "POST"]
)
@role_required("student")
def take(course_id):
    """Отображает квиз и обрабатывает ответы студента."""

    student_id = g.user["id"]

    course = get_course_by_id(course_id)

    if course is None:
        abort(404)

    # Проверка записи на опубликованный курс
    if not has_course_access(student_id, course_id):
        abort(403)

    quiz = get_quiz(course_id)

    if quiz is None:
        abort(404)

    progress = get_course_progress(
        student_id,
        course_id
    )

    # Квиз доступен только после прохождения всех уроков
    if progress["total_lessons"] == 0:
        abort(403)

    if progress["completed_lessons"] < progress["total_lessons"]:
        abort(403)

    questions = get_student_questions(quiz["id"])

    if request.method == "POST":

        try:

            attempt_id = submit_quiz(
                student_id,
                quiz,
                questions,
                request.form
            )

        except ValueError as error:
            flash(str(error), "error")

        except JavaServiceError:
            flash(
                "Не удалось проверить ответы. Попробуйте позже",
                "error"
            )

        else:

            return redirect(
                url_for(
                    "quizzes.result",
                    attempt_id=attempt_id
                )
            )

    return render_template(
        "quizzes/take.html",
        course=course,
        quiz=quiz,
        questions=questions
    )


@quizzes_bp.route("/quiz-attempts/<int:attempt_id>")
@role_required("student")
def result(attempt_id):
    """Отображает результат квиза и рекомендации студенту."""

    student_id = g.user["id"]

    attempt = get_attempt_by_id(
        attempt_id,
        student_id
    )

    if attempt is None:
        abort(404)

    if not has_course_access(
        student_id,
        attempt["course_id"]
    ):
        abort(403)

    scores = get_attempt_scores(
        student_id,
        attempt["quiz_id"]
    )

    recommendations = get_recommendations(
        attempt_id,
        student_id
    )

    try:

        best_score = get_best_score(scores)

    except JavaServiceError:

        best_score = None

    return render_template(
        "quizzes/result.html",
        attempt=attempt,
        best_score=best_score,
        attempts_count=len(scores),
        recommendations=recommendations
    )