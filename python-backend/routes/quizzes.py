from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from routes.auth import role_required
from routes.courses import get_owned_course

from services.quiz_service import (
    get_quiz,
    get_quiz_questions,
    parse_quiz_form,
    save_quiz,
    delete_quiz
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

    questions = {}

    if quiz is not None:
        questions = get_quiz_questions(quiz["id"])

    if request.method == "POST":

        try:
            title, quiz_questions = parse_quiz_form(request.form)

            save_quiz(
                course_id,
                title,
                quiz_questions
            )

        except ValueError as error:
            flash(str(error), "error")

        else:
            if quiz is None:
                flash("Квиз успешно создан", "success")
            else:
                flash("Квиз успешно обновлён", "success")

            return redirect(
                url_for("courses.details", course_id=course_id)
            )

    return render_template(
        "quizzes/create.html",
        course=course,
        quiz=quiz,
        questions=questions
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