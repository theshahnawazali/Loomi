from fastapi import Request
from fastapi.responses import JSONResponse

from .exception import AppExceptions



async def input_filed_empty_handler(
    request : Request,
    exc : AppExceptions
):
    return JSONResponse(
        status_code=exc.status,
        content={
            "success" : False,
            "message" : exc.message
        }
    )