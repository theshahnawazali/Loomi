from app.database.connection import SessionLocal

def get_db():
    """Provide a database session and close it after use."""
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
