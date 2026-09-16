import jwt
import secrets
import hashlib
import bcrypt
from fastapi import HTTPException, Header
from datetime import datetime, timezone, timedelta
from .config import SECRET_KEY, ALGORITHM
from app.models import *
from sqlalchemy.orm import Session

def create_access_token(
    user_id : int
):
    """
    Generate a short-lived access token.

    Args: ID of Authenticate user

    Return: Encoded JWT access token in string.
    """
    payload = {
        "sub" : str(user_id),
        "type" : "access",
        "exp" : datetime.now(timezone.utc) + timedelta(minutes=30)
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def hash_refresh_token(token: str):
    """
    Create and return hash of Refresh token
    """
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def create_refresh_token(
    user_id: int,
    db: Session
):
    """
    Generate and store a long-lived refresh token.

    Args:
        user_id (int): ID of the authenticated user.
        db (Session): Current database session.

    Returns:
        str: Plain refresh token.
    """

    # Generate a secure random refresh token
    refresh_token = secrets.token_urlsafe(64)

    # Store only the hash in the database
    token_hash = hash_refresh_token(refresh_token)

    session = UserSessions(
        user_id=user_id,
        refresh_token_hash=token_hash,
        revoke=False,
        expired_at=(
            datetime.now(timezone.utc) + timedelta(days=30)
        )
    )

    db.add(session)

    # Commit will be handled by the signup route
    return refresh_token

def verify_access_token(
    token : str
):
    """
    Validate JWT access token.

    Checks signature, expiration, and token type.
    Raises HTTPException for invalid tokens.
    """
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        if payload.get("type") != "access":
            raise HTTPException(
                status_code=401,
                detail="invalid_access_token" 
            )

        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="invalid_access_token"
        )



def hash_password(password: str) -> str:
    """
    Hash a plain-text password using bcrypt.
    """

    password_bytes = password.encode("utf-8")

    hashed_password = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed_password.decode("utf-8")


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """
    Check whether the plain password matches
    the stored bcrypt hash.
    """

    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )