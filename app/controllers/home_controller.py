from flask import Blueprint, render_template

# A Blueprint groups related routes together. This one holds the home page route.
home_bp = Blueprint("home", __name__)


@home_bp.route("/")
def index():
    # Render the HTML template instead of returning plain text.
    return render_template("index.html")