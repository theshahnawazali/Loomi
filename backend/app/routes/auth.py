import re
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from app.exceptions import *
from app.models import *
from app.schemas.auth import SignUp, Login, RefreshToken, ResetPassword
from app.database.dependancies import get_db
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.database.connection import get_supabase
from supabase_auth.errors import AuthApiError
from app.core.dependancies import get_current_user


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

    try:

        supabase = await get_supabase()

        response = await supabase.auth.sign_up(
            {
                "email": data.email,
                "password": data.password,
                "options": {
                    "data": {
                        "display_name": data.name
                    }
                }
            }
        )

        return response
    
    except AuthApiError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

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


    try:
        supabase = await get_supabase()

        response = await supabase.auth.sign_in_with_password(
            {
                "email": data.email,
                "password": data.password,
            }
        )

        return response
    
    except AuthApiError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@router.post("/auth/refresh")
async def refresh_token(
    data : RefreshToken,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    """
    Generete a new access token

    Args: Required refresh token

    Return : JWT based access token
    """
    try:
        supabase = await get_supabase()

        response = await supabase.auth.refresh_session(data.token)

        return response
    except AuthApiError as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.get("/auth/logout")
async def user_logout(
    user = Depends(get_current_user)
):
    try:
        supabase = await get_supabase()

        response =  await supabase.auth.sign_out()

        return response
    
    except AuthApiError as e:
            raise HTTPException(
                status_code=500,
                detail=str(e)
            )


@router.get("/auth/me")
async def me(
    user  = Depends(get_current_user)
):
    return user

@router.post("/auth/update-password")
async def update_password(
    data : ResetPassword,
    user = Depends(get_current_user)
):
    try:
        supabase = get_supabase()

        response = supabase.auth.update_user(
            {"password": data.new_password}
        )

        return response
    
    except AuthApiError as e:
                raise HTTPException(
                    status_code=500,
                    detail=str(e)
                )