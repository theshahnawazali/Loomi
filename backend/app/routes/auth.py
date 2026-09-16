import re
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from app.exceptions import *
from app.models import *
from app.schemas.auth import SignUp, Login, RefreshToken
from app.core.security import hash_password, verify_password, create_access_token, verify_access_token, create_refresh_token
from app.database.dependancies import get_db
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import select


router = APIRouter(tags=["auth"])

@router.post("/auth/signup")
async def signup(
    data : SignUp,
    db : Session = Depends(get_db)
):
    if data.email == "" or data.password == "" or data.name == "":
        raise InputFieldCannotBeEmpty

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data.email):
        raise InputValidEmail

    if len(data.password) < 8:
        raise PasswordLength

    hashed_password = hash_password(password=data.password)

    try:
        user = User(
            name=data.name,
            email=data.email,
            password=hashed_password
        )

        db.add(user)
        db.flush()

        user_id = user.id

        token = create_access_token(user_id=user_id)
        refresh_token = create_refresh_token(user_id=user_id, db=db)

        db.commit()

        return {
            "success" : True,
            "user_id" : user_id,
            "access_token" : token,
            "refresh_token" : refresh_token
        }

    except IntegrityError:
        db.rollback()
        raise EmailAlreadyExist

@router.post("/auth/login")
async def login(
    data : Login,
    db : Session = Depends(get_db)
):
    if data.email == "" or data.password == "":
        raise InputFieldCannotBeEmpty

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data.email):
        raise InputValidEmail
    
    if len(data.password) < 8:
        raise PasswordLength

    user = db.scalar(
        select(User).where(User.email == data.email)
    )

    if user:
        if verify_password(data.password,user.password):
            access_token = create_access_token(user_id=user.id)
            refresh_token = create_refresh_token(user_id=user.id, db=db)

            try:
                session = UserSessions(
                    user_id = user.id,
                    refresh_token_hash = refresh_token,
                    expired_at = datetime.now(timezone.utc) + timedelta(days=90)
                )

                db.add(session)
                db.commit()

                return {
                    "success" : True,
                    "user_id" : user.id,
                    "access_token" : access_token,
                    "refresh_token" : refresh_token
                }
            except IntegrityError:
                db.rollback()
                raise Exception("Unable to add session detail in database.")
       
    else:
        raise EmailDoesNotExist


@router.post("/auth/refresh")
def refresh_token(
    data : RefreshToken,
    db : Session = Depends(get_db)
):
    """
    Generete a new access token

    Args: Required refresh token

    Return : JWT based access token
    """
    if data.token == "":
        return Exception("Refresh token can not be empty.")
    
    session = db.scalar(
        select(UserSessions).where(UserSessions.refresh_token_hash == data.token)
    )

    if session:
        access_token = create_access_token(user_id=session.user_id)

        return {
            "success" : True,
            "access_token" : access_token
        }
    else:
        return Exception("Invalid refresh token.")