from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from app.config import Config
from app.controllers.air_quality_controller import air_quality_bp
from app.controllers.home_controller import home_bp

# The database object. Models will import this and use it to talk to MySQL.
db = SQLAlchemy()


def create_app():
    """Build and configure the Flask app. run.py calls this function."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Stop early with a clear message if the database URL is missing.
    if not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("DATABASE_URL is not set. Check your .env file.")

    # Connect the database object to this app.
    db.init_app(app)

    # Register the controllers (blueprints) that hold the routes.
    app.register_blueprint(home_bp)
    app.register_blueprint(air_quality_bp)

    return app