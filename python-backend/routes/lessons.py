from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort,
    g,
    send_from_directory
)

import config

from routes.auth import role_required, login_required
from routes.courses import get_owned_course
from services.enrollment_service import has_course_access

from services.image_service import save_image, delete_image

from services.lesson_service import (
    get_lesson_by_id,
    validate_lesson,
    create_lesson,
    update_lesson,
    delete_lesson,
    complete_lesson,
    is_lesson_completed
)
from services.progress_service import get_course_progress


lessons_bp = Blueprint("lessons", __name__)


def get_owned_lesson(lesson_id):
    """Проверяет права преподавателя на управление уроком."""

    lesson = get_lesson_by_id(lesson_id)

    if lesson is None:
        abort(404)

    if lesson["teacher_id"] != g.user["id"]:
        abort(403)

    return lesson

def get_accessible_lesson(lesson_id):
    """Проверяет право пользователя на просмотр урока."""

    lesson = get_lesson_by_id(lesson_id)

    if lesson is None:
        abort(404)

    # Преподаватель имеет доступ к своим урокам
    if g.user["role"] == "teacher":

        if lesson["teacher_id"] == g.user["id"]:
            return lesson

    # Студент должен быть записан на опубликованный курс
    elif g.user["role"] == "student":

        allowed = has_course_access(
            g.user["id"],
            lesson["course_id"]
        )

        if allowed:
            return lesson

    abort(403)

@lessons_bp.route(
    "/courses/<int:course_id>/lessons/create",
    methods=["GET", "POST"]
)
@role_required("teacher")
def create(course_id):
    """Создаёт урок внутри курса."""

    course = get_owned_course(course_id)

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        image = request.files.get("image")

        error = validate_lesson(title, content)

        if error is not None:
            flash(error, "error")

        else:
            try:
                image_path = save_image(image)

            except ValueError as error:
                flash(str(error), "error")

            else:
                try:
                    create_lesson(
                        course_id,
                        title,
                        content,
                        image_path
                    )

                except Exception:
                    delete_image(image_path)
                    raise

                flash("Урок успешно добавлен", "success")

                return redirect(
                    url_for("courses.details", course_id=course_id)
                )

    return render_template(
        "lessons/create.html",
        course=course
    )


@lessons_bp.route("/lessons/<int:lesson_id>")
@login_required
def details(lesson_id):
    """Отображает содержание доступного урока."""

    lesson = get_accessible_lesson(lesson_id)

    completed = False
    quiz_available = False

    if g.user["role"] == "student":

        completed = is_lesson_completed(
            g.user["id"],
            lesson_id
        )

        # Проверяем доступность квиза на последнем уроке
        if lesson["next_lesson_id"] is None and completed:

            progress = get_course_progress(
                g.user["id"],
                lesson["course_id"]
            )

            if (
                progress["has_quiz"]
                and progress["total_lessons"] > 0
                and progress["completed_lessons"]
                == progress["total_lessons"]
            ):
                quiz_available = True

    return render_template(
        "lessons/details.html",
        lesson=lesson,
        completed=completed,
        quiz_available=quiz_available
    )

@lessons_bp.route(
    "/lessons/<int:lesson_id>/edit",
    methods=["GET", "POST"]
)
@role_required("teacher")
def edit(lesson_id):
    """Редактирует урок."""

    lesson = get_owned_lesson(lesson_id)

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()

        image = request.files.get("image")
        remove_image = request.form.get("remove_image")

        error = validate_lesson(title, content)

        if error is not None:
            flash(error, "error")

        else:
            old_image = lesson["image_path"]
            image_path = old_image
            new_image = None

            try:
                if image and image.filename:
                    new_image = save_image(image)
                    image_path = new_image

                elif remove_image:
                    image_path = None

            except ValueError as error:
                flash(str(error), "error")

            else:
                try:
                    updated = update_lesson(
                        lesson_id,
                        title,
                        content,
                        image_path
                    )

                except Exception:
                    delete_image(new_image)
                    raise

                if not updated:
                    delete_image(new_image)
                    abort(404)

                if old_image != image_path:
                    delete_image(old_image)

                flash("Урок успешно изменён", "success")

                return redirect(
                    url_for(
                        "courses.details",
                        course_id=lesson["course_id"]
                    )
                )

    return render_template(
        "lessons/edit.html",
        lesson=lesson
    )


@lessons_bp.route(
    "/lessons/<int:lesson_id>/delete",
    methods=["POST"]
)
@role_required("teacher")
def delete(lesson_id):
    """Удаляет урок и связанное изображение."""

    lesson = get_owned_lesson(lesson_id)

    deleted_lesson = delete_lesson(
        lesson_id,
        lesson["course_id"]
    )

    if deleted_lesson is None:
        abort(404)

    delete_image(deleted_lesson["image_path"])

    flash("Урок удалён", "success")

    return redirect(
        url_for(
            "courses.details",
            course_id=lesson["course_id"]
        )
    )


@lessons_bp.route("/lessons/<int:lesson_id>/image")
@login_required
def image(lesson_id):
    """Возвращает изображение после проверки доступа."""

    lesson = get_accessible_lesson(lesson_id)

    if not lesson["image_path"]:
        abort(404)

    response = send_from_directory(
        config.UPLOAD_FOLDER,
        lesson["image_path"]
    )

    response.cache_control.no_store = True

    return response

@lessons_bp.route(
    "/lessons/<int:lesson_id>/complete",
    methods=["POST"]
)
@role_required("student")
def complete(lesson_id):
    """Отмечает урок как пройденный."""

    # Проверка доступа студента к уроку
    get_accessible_lesson(lesson_id)

    completed = complete_lesson(
        g.user["id"],
        lesson_id
    )

    if completed:
        flash("Урок успешно пройден", "success")
    else:
        flash("Этот урок уже пройден", "info")

    return redirect(
        url_for("lessons.details", lesson_id=lesson_id)
    )