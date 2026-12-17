from functools import wraps

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    g,
    abort
)

from services.auth_service import (
    register_user,
    authenticate_user,
    get_user_by_id
)


auth_bp = Blueprint("auth", __name__)


@auth_bp.before_app_request
def load_logged_in_user():
    """Загружает текущего пользователя."""

    user_id = session.get("user_id")

    if user_id is None:
        g.user = None
    else:
        g.user = get_user_by_id(user_id)

        if g.user is None:
            session.clear()


def login_required(view):
    """Проверяет авторизацию пользователя."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):

        if g.user is None:
            flash("Необходимо войти в аккаунт", "error")
            return redirect(url_for("auth.login"))

        return view(*args, **kwargs)

    return wrapped_view


def role_required(role):
    """Проверяет роль пользователя."""

    def decorator(view):

        @wraps(view)
        def wrapped_view(*args, **kwargs):

            if g.user is None:
                return redirect(url_for("auth.login"))

            if g.user["role"] != role:
                abort(403)

            return view(*args, **kwargs)

        return wrapped_view

    return decorator


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Регистрация пользователя."""

    if g.user is not None:
        return redirect(url_for("index"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "")

        if password != confirm_password:
            flash("Пароли не совпадают", "error")
            return render_template("auth/register.html")

        success, message = register_user(
            full_name,
            email,
            password,
            role
        )

        if success:
            flash(message, "success")
            return redirect(url_for("auth.login"))
        else:
            flash(message, "error")

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Авторизация пользователя."""

    if g.user is not None:
        return redirect(url_for("index"))

    if request.method == "POST":

        email = request.form.get("email", "")
        password = request.form.get("password", "")

        user = authenticate_user(email, password)

        if user is None:
            flash("Неверная почта или пароль", "error")
        else:
            session.clear()
            session["user_id"] = user["id"]

            return redirect(url_for("index"))

    return render_template("auth/login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Завершает пользовательскую сессию."""

    session.clear()

    return redirect(url_for("index"))