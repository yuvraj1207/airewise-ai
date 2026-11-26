from flask_sqlalchemy import SQLAlchemy

# The database object. It lives in its own file so models and repositories can import it
# without importing the whole app package, which avoids a circular import.
db = SQLAlchemy()