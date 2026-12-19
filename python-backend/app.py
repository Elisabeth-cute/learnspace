from flask import Flask, render_template, jsonify, request
from flask_wtf.csrf import CSRFProtect

import psycopg

import config

from database import get_connection

from routes.auth import auth_bp
from routes.courses import courses_bp
from routes.lessons import lessons_bp
from routes.enrollments import enrollments_bp
from routes.quizzes import quizzes_bp

from services.course_service import get_published_courses


app = Flask(__name__)

app.config["SECRET_KEY"] = config.SECRET_KEY
app.config["UPLOAD_FOLDER"] = config.UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024


# Защита форм
csrf = CSRFProtect(app)


# Подключение маршрутов
app.register_blueprint(auth_bp)
app.register_blueprint(courses_bp)
app.register_blueprint(lessons_bp)
app.register_blueprint(enrollments_bp)
app.register_blueprint(quizzes_bp)


@app.route("/")
def index():
    """Отображает каталог опубликованных курсов."""

    search = request.args.get("search", "").strip()

    courses = get_published_courses(search)

    return render_template(
        "courses/catalog.html",
        courses=courses,
        search=search
    )


@app.route("/health")
def health():
    """Проверяет доступность приложения и базы данных."""

    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) AS total FROM users")
                cursor.fetchone()

        return jsonify({
            "status": "ok",
            "database": "connected"
        })

    except psycopg.Error:
        app.logger.exception("Ошибка подключения к базе данных")

        return jsonify({
            "status": "error",
            "database": "unavailable"
        }), 503