from flask import Flask, session
from sqlalchemy.exc import SQLAlchemyError

from app.config import Config
from app.controllers.air_quality_controller import air_quality_bp
from app.controllers.assistant_controller import assistant_bp
from app.controllers.auth_controller import auth_bp
from app.controllers.history_controller import history_bp
from app.controllers.home_controller import home_bp
from app.controllers.map_controller import map_bp
from app.controllers.tracker_controller import tracker_bp
from app.extensions import db
from app.repositories.user_repository import get_user_by_id


def create_app(test_config=None):
    """Build and configure the Flask app.
    `test_config` can be a dict of overrides for testing.
    """
    app = Flask(__name__)
    # Load default config
    app.config.from_object(Config)
    # Apply test overrides if supplied
    if test_config:
        app.config.update(test_config)
    # Ensure a database URL exists; in testing default to in-memory SQLite
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        if app.config.get("TESTING"):
            app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        else:
            raise RuntimeError("DATABASE_URL is not set. Check your .env file.")
    # Connect the database object to this app.
    db.init_app(app)

    @app.context_processor
    def inject_current_user():
        user_id = session.get("user_id")
        if not user_id:
            return {"current_user": None}
        try:
            return {"current_user": get_user_by_id(user_id)}
        except SQLAlchemyError:
            return {"current_user": None}

    # Register the controllers (blueprints) that hold the routes.
    app.register_blueprint(home_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(air_quality_bp)
    app.register_blueprint(assistant_bp)
    app.register_blueprint(map_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(tracker_bp)
    return app
