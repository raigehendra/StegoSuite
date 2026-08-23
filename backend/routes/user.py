# from fastapi import APIRouter, Form, File, UploadFile
# from database.models import UserSignup, UserLogin
# from services.user_services import register_user, login_user
# from stego.imagestego import image_stego
# from stego.imagedecode import image_decode
# from stego.audiostego import audio_stego
# from stego.audiodecode import audio_decode

# router = APIRouter()


# @router.post("/signup")
# async def signup(user: UserSignup):
#     result = await register_user(user)
#     return result


# @router.post("/")
# async def login(user: UserLogin):
#     result = await login_user(user)
#     return result


# @router.post("/imageembed")
# async def image_embed(
#     image: UploadFile = File(...),
#     message: str = Form(...),
#     password: str = Form(...)
# ):
#     return await image_stego(image, message, password)


# @router.post("/imagedecode")
# async def image_decode_route(
#     image: UploadFile = File(...),
#     password: str = Form(...)
# ):
#     return await image_decode(image, password)


# @router.post("/audioembed")
# async def audio_embed(
#     audio: UploadFile = File(...),
#     message: str = Form(...),
#     password: str = Form(...)
# ):
#     return await audio_stego(audio, message, password)


# @router.post("/audiodecode")
# async def audio_decode_route(
#     audio: UploadFile = File(...),
#     password: str = Form(...)
# ):
#     return await audio_decode(audio, password)
from datetime import  timezone
from fastapi import APIRouter, Form, File, UploadFile
from database.models import UserSignup, UserLogin
from services.user_services import register_user, login_user
from stego.imagestego import image_stego
from stego.imagedecode import image_decode
from stego.audiostego import audio_stego
from stego.audiodecode import audio_decode
from configuration import history_collection, users_collection
from bson import ObjectId
from bson.errors import InvalidId

router = APIRouter()


@router.post("/signup")
async def signup(user: UserSignup):
    result = await register_user(user)
    return result


@router.post("/")
async def login(user: UserLogin):
    result = await login_user(user)
    return result


@router.post("/imageembed")
async def image_embed(
    image: UploadFile = File(...),
    message: str = Form(...),
    password: str = Form(...),
    user_id: str = Form("")
):
    return await image_stego(image, message, password, user_id)


@router.post("/imagedecode")
async def image_decode_route(
    image: UploadFile = File(...),
    password: str = Form(...),
    user_id: str = Form("")
):
    return await image_decode(image, password, user_id)


@router.post("/audioembed")
async def audio_embed(
    audio: UploadFile = File(...),
    message: str = Form(...),
    password: str = Form(...),
    user_id: str = Form("")
):
    return await audio_stego(audio, message, password, user_id)


@router.post("/audiodecode")
async def audio_decode_route(
    audio: UploadFile = File(...),
    password: str = Form(...),
    user_id: str = Form("")
):
    return await audio_decode(audio, password, user_id)


@router.get("/history/{user_id}")
async def get_history(user_id: str):
    """All hide/extract attempts for this user, newest first - powers the
    dashboard's stat cards and Recent activity list."""
    records = list(
        history_collection.find({"user_id": user_id}).sort("timestamp", -1).limit(50)
    )
    for r in records:
        r["_id"] = str(r["_id"])
        ts = r["timestamp"]
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        r["timestamp"] = ts.isoformat()
    return {"history": records}


@router.get("/profile/{user_id}")
async def get_profile(user_id: str):
    try:
        oid = ObjectId(user_id)
    except InvalidId:
        return {"message": "Invalid user id"}

    db_user = users_collection.find_one({"_id": oid})
    if db_user is None:
        return {"message": "User not found"}

    return {
        "username": db_user.get("username", ""),
        "email": db_user.get("email", ""),
    }