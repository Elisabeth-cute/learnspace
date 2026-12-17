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
        flash("Повторная запись невозможна или курс недоступен", "error")

    return redirect(
        url_for("courses.details", course_id=course_id)
    )


@enrollments_bp.route("/my-learning")
@role_required("student")
def my_learning():
    """Отображает курсы текущего студента."""

    courses = get_student_courses(g.user["id"])

    return render_template(
        "courses/my_learning.html",
        courses=courses
    )