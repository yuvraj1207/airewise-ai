from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.repositories.user_repository import get_user_by_id
from app.services.auth_service import authenticate_user, register_user, update_user_health_profile

auth_bp = Blueprint("auth", __name__)


def _safe_next_url(target):
    """Allow redirects only to local relative paths."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("home.index")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Render the login form and authenticate credentials."""
    if session.get("user_id"):
        return redirect(url_for("home.index"))

    next_url = request.args.get("next") or request.form.get("next", "")
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        try:
            user = authenticate_user(email, password)
        except ValueError as error:
            return render_template("login.html", error=str(error), email=email.strip(), next_url=next_url)

        session["user_id"] = user.id
        session["user_name"] = user.name
        flash(f"Welcome back, {user.name}!")
        return redirect(_safe_next_url(next_url))

    return render_template("login.html", error=None, email="", next_url=next_url)


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    """Render the sign-up form, create the user in the DB, and log them in."""
    if session.get("user_id"):
        return redirect(url_for("home.index"))

    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", ""),
            "email": request.form.get("email", ""),
            "asthma": request.form.get("asthma") == "on",
            "children": request.form.get("children") == "on",
            "cycles": request.form.get("cycles") == "on",
            "outdoor": request.form.get("outdoor") == "on",
        }
        try:
            user = register_user(
                name=form_data["name"],
                email=form_data["email"],
                password=request.form.get("password", ""),
                confirm_password=request.form.get("confirm_password", ""),
                has_asthma=form_data["asthma"],
                has_children=form_data["children"],
                cycles_to_work=form_data["cycles"],
                exercises_outdoors=form_data["outdoor"],
            )
        except ValueError as error:
            return render_template("signup.html", error=str(error), form=form_data)

        session["user_id"] = user.id
        session["user_name"] = user.name
        flash(f"Account created! Welcome to AirWise AI, {user.name}.")
        return redirect(url_for("home.index"))

    return render_template("signup.html", error=None, form={})


@auth_bp.route("/account/profile", methods=["GET", "POST"])
def edit_profile():
    """View and update the logged-in user's detailed health and lifestyle profile."""
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth.login", next="/account/profile"))

    user = get_user_by_id(user_id)
    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        form_data = {
            "home_city": request.form.get("home_city", ""),
            "age_group": request.form.get("age_group", ""),
            "commute_duration_mins": request.form.get("commute_duration_mins", ""),
            "has_asthma": request.form.get("has_asthma") == "on",
            "has_copd": request.form.get("has_copd") == "on",
            "has_heart_condition": request.form.get("has_heart_condition") == "on",
            "has_diabetes": request.form.get("has_diabetes") == "on",
            "is_pregnant": request.form.get("is_pregnant") == "on",
            "is_smoker": request.form.get("is_smoker") == "on",
            "has_children": request.form.get("has_children") == "on",
            "cycles_to_work": request.form.get("cycles_to_work") == "on",
            "exercises_outdoors": request.form.get("exercises_outdoors") == "on",
            "occupation_outdoor": request.form.get("occupation_outdoor") == "on",
            "health_notes": request.form.get("health_notes", ""),
        }
        try:
            update_user_health_profile(user.id, form_data)
        except ValueError as error:
            return render_template("profile.html", user=user, form=form_data, error=str(error))

        flash("Your health profile has been updated. AI tips will now use these details.")
        return redirect(url_for("auth.edit_profile"))

    return render_template("profile.html", user=user, form=None, error=None)


@auth_bp.route("/logout", methods=["GET", "POST"])
def logout():
    """Clear the user session and return to the home page."""
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("home.index"))
