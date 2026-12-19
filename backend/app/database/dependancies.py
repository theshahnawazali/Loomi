from app.database.connection import database


def get_db():
    """Provide a database session and close it after use."""

    db = database.get_session()

    try:
        yield db

    finally:
        db.close()