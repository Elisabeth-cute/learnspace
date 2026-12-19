from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    abort,
    g
)

from routes.auth import role_required

from services.course_service import get_course_by_id

from services.enrollment_service import (
    enroll_student,
    get_student_courses
)

from services.progress_service import get_course_progress
from services.streak_service import get_student_streak
from services.java_service import JavaServiceError


enrollments_bp = Blueprint("enrollments", __name__)


@enrollments_bp.route(
    "/courses/<int:course_id>/enroll",
    methods=["POST"]
)
@role_required("student")
def enroll(course_id):
    """Обрабатывает запись студента на курс."""

    course = get_course_by_id(course_id)

    if course is None:
        abort(404)

    if not course["is_published"]:
        abort(404)

    success = enroll_student(
        g.user["id"],
        course_id
    )

    if success:
        flash("Вы успешно записались на курс", "success")
    else:
        flash(
            "Повторная запись невозможна или курс недоступен",
            "error"
        )

    return redirect(
        url_for("courses.details", course_id=course_id)
    )


@enrollments_bp.route("/my-learning")
@role_required("student")
def my_learning():
    """Отображает курсы, прогресс и серию обучения студента."""

    student_id = g.user["id"]

    courses = get_student_courses(student_id)

    # Получение прогресса по каждому курсу
    for course in courses:

        course["learning_progress"] = get_course_progress(
            student_id,
            course["id"]
        )

    # Получение серии учебной активности
    try:
        streak = get_student_streak(student_id)

    except JavaServiceError:
        streak = None

    return render_template(
        "courses/my_learning.html",
        courses=courses,
        streak=streak
    )