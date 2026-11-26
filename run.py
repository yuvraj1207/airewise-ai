from sqlalchemy import inspect, text

from app import create_app
from app.extensions import db
import app.models  # noqa: F401 (registers all tables)

# Build the app using the factory in app/__init__.py
app = create_app()


def _ensure_schema_columns():
    """Add any newly introduced nullable columns to pre-existing tables."""
    inspector = inspect(db.engine)
    if inspector.has_table("user_profile"):
        columns = {col["name"] for col in inspector.get_columns("user_profile")}
        if "user_id" not in columns:
            db.session.execute(text("ALTER TABLE user_profile ADD COLUMN user_id INTEGER NULL"))
            db.session.commit()


# Create any missing database tables from the models. Existing tables are left alone.
with app.app_context():
    db.create_all()
    _ensure_schema_columns()

if __name__ == "__main__":
    # debug=True reloads the server when you save a file and shows error details
    # in the browser while developing. Turn it off before deployment.
    app.run(debug=True)