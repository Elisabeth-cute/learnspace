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

from services.course_service import (
    get_teacher_courses,
    get_course_by_id,
    validate_course,
    create_course,
    update_course,
    delete_course,
    publish_course,
    unpublish_course
)
from services.lesson_service import get_course_lessons
from services.enrollment_service import is_enrolled
from services.quiz_service import get_quiz
from services.progress_service import get_course_progress


courses_bp = Blueprint("courses", __name__)


def get_owned_course(course_id):
    """Проверяет существование курса и права преподавателя."""

    course = get_course_by_id(course_id)

    if course is None:
        abort(404)

    if course["teacher_id"] != g.user["id"]:
        abort(403)

    return course


@courses_bp.route("/my-courses")
@role_required("teacher")
def my_courses():
    """Отображает собственные курсы преподавателя."""

    courses = get_teacher_courses(g.user["id"])

    return render_template(
        "courses/my_courses.html",
        courses=courses
    )


@courses_bp.route("/courses/create", methods=["GET", "POST"])
@role_required("teacher")
def create():
    """Создаёт новый курс."""

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()

        error = validate_course(title, description)

        if error is not None:
            flash(error, "error")
        else:
            create_course(
                g.user["id"],
                title,
                description
            )

            flash("Курс успешно создан", "success")

            return redirect(url_for("courses.my_courses"))

    return render_template("courses/create.html")


@courses_bp.route("/courses/<int:course_id>")
def details(course_id):
    """Отображает курс, уроки, прогресс и итоговый квиз."""

    course = get_course_by_id(course_id)

    if course is None:
        abort(404)

    is_owner = False
    enrolled = False
    progress = None

    if g.user is not None:

        if g.user["role"] == "teacher":
            is_owner = g.user["id"] == course["teacher_id"]

        elif g.user["role"] == "student":

            enrolled = is_enrolled(
                g.user["id"],
                course_id
            )

    # Черновик доступен только владельцу курса
    if not course["is_published"] and not is_owner:
        abort(404)

    lessons = get_course_lessons(course_id)
    quiz = get_quiz(course_id)

    # Прогресс доступен только записанному студенту
    if enrolled:

        progress = get_course_progress(
            g.user["id"],
            course_id
        )

    return render_template(
        "courses/details.html",
        course=course,
        is_owner=is_owner,
        enrolled=enrolled,
        lessons=lessons,
        quiz=quiz,
        progress=progress
    )


@courses_bp.route(
    "/courses/<int:course_id>/edit",
    methods=["GET", "POST"]
)
@role_required("teacher")
def edit(course_id):
    """Редактирует собственный курс."""

    course = get_owned_course(course_id)

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()

        error = validate_course(title, description)

        if error is not None:
            flash(error, "error")
        else:
            updated = update_course(
                course_id,
                g.user["id"],
                title,
                description
            )

            if not updated:
                abort(404)

            flash("Изменения сохранены", "success")

            return redirect(url_for("courses.my_courses"))

    return render_template(
        "courses/edit.html",
        course=course
    )


@courses_bp.route(
    "/courses/<int:course_id>/delete",
    methods=["POST"]
)
@role_required("teacher")
def delete(course_id):
    """Удаляет курс."""

    get_owned_course(course_id)

    deleted = delete_course(course_id, g.user["id"])

    if not deleted:
        abort(404)

    flash("Курс удалён", "success")

    return redirect(url_for("courses.my_courses"))


@courses_bp.route(
    "/courses/<int:course_id>/publish",
    methods=["POST"]
)
@role_required("teacher")
def publish(course_id):
    """Публикует курс."""

    get_owned_course(course_id)

    published = publish_course(course_id, g.user["id"])

    if published:
        flash("Курс успешно опубликован", "success")
    else:
        flash(
            "Для публикации необходимо добавить хотя бы один урок",
            "error"
        )

    return redirect(url_for("courses.my_courses"))


@courses_bp.route(
    "/courses/<int:course_id>/unpublish",
    methods=["POST"]
)
@role_required("teacher")
def unpublish(course_id):
    """Снимает курс с публикации."""

    get_owned_course(course_id)

    updated = unpublish_course(course_id, g.user["id"])

    if not updated:
        abort(404)

    flash("Курс снят с публикации", "success")

    return redirect(url_for("courses.my_courses"))