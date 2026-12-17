from flask import Flask, render_template, jsonify
from flask_wtf.csrf import CSRFProtect

import psycopg

import config

from database import get_connection
from routes.auth import auth_bp


app = Flask(__name__)

app.config["SECRET_KEY"] = config.SECRET_KEY
app.config["UPLOAD_FOLDER"] = config.UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024


# Защита форм
csrf = CSRFProtect(app)


# Подключение маршрутов авторизации
app.register_blueprint(auth_bp)


@app.route("/")
def index():
    return render_template("base.html")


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