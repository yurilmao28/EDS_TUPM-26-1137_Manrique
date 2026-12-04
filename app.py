
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
)
from werkzeug.security import (
    generate_password_hash,
    check_password_hash,
)
from functools import wraps
from pathlib import Path
import sqlite3
import os


# --------------------------------------------------
# 1. FLASK CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "change-this-development-secret-key"
)

INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)

DATABASE = INSTANCE_DIR / "users.db"


# --------------------------------------------------
# 2. DATABASE CONNECTION
# --------------------------------------------------

def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


init_db()


# --------------------------------------------------
# 3. LOGIN PROTECTION
# --------------------------------------------------

def login_required(route_function):
    @wraps(route_function)
    def decorated_function(*args, **kwargs):

        if "user_id" not in session:
            flash("Please sign in to access that page.", "warning")
            return redirect(url_for("signin"))

        return route_function(*args, **kwargs)

    return decorated_function


# --------------------------------------------------
# 4. HOME PAGE
# --------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


# --------------------------------------------------
# 5. SIGN UP
# --------------------------------------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not username or not email or not password:
            flash("Please complete all required fields.", "danger")
            return redirect(url_for("signup"))

        if len(password) < 8:
            flash(
                "Password must contain at least 8 characters.",
                "danger"
            )
            return redirect(url_for("signup"))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("signup"))

        hashed_password = generate_password_hash(password)

        connection = get_db_connection()

        try:
            connection.execute(
                """
                INSERT INTO users (username, email, password)
                VALUES (?, ?, ?)
                """,
                (username, email, hashed_password)
            )

            connection.commit()

            flash(
                "Account created successfully! You can now sign in.",
                "success"
            )

            return redirect(url_for("signin"))

        except sqlite3.IntegrityError:
            flash(
                "That email address is already registered.",
                "danger"
            )

        finally:
            connection.close()

    return render_template("signup.html")


# --------------------------------------------------
# 6. SIGN IN
# --------------------------------------------------

@app.route("/signin", methods=["GET", "POST"])
def signin():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        connection = get_db_connection()

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        connection.close()

        if user and check_password_hash(
            user["password"], password
        ):

            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]

            flash(
                f"Welcome back, {user['username']}!",
                "success"
            )

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("signin.html")


# --------------------------------------------------
# 7. DASHBOARD
# --------------------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():

    return render_template(
        "dashboard.html",
        username=session.get("username")
    )


# --------------------------------------------------
# 8. DATASET AND ANALYSIS PAGE
# --------------------------------------------------

@app.route("/analysis")
@login_required
def analysis():

    results_dir = (
        BASE_DIR / "analysis" / "results"
    )

    summary_path = (
        results_dir / "gps_analysis_summary.txt"
    )

    if summary_path.exists():
        summary = summary_path.read_text(
            encoding="utf-8"
        )
    else:
        summary = "Analysis summary is not available."

    graphs = [
        "gps_position_over_time.png",
        "gps_position_changes.png",
        "gps_geographic_track.png",
        "wind_group_comparison.png",
    ]

    animations = [
        "gps_trajectory_animation.html",
        "position_change_animation.html",
    ]

    return render_template(
        "analysis.html",
        summary=summary,
        graphs=graphs,
        animations=animations,
    )


# --------------------------------------------------
# 9. ABOUT / METHODOLOGY PAGE
# --------------------------------------------------

@app.route("/about")
def about():

    return render_template("about.html")


# --------------------------------------------------
# 10. SIGN OUT
# --------------------------------------------------

@app.route("/signout")
@login_required
def signout():

    session.clear()

    flash("You have signed out successfully.", "success")

    return redirect(url_for("index"))


# --------------------------------------------------
# 11. RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
