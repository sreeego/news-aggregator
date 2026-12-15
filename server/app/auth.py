from datetime import datetime, timedelta, timezone

from bson import ObjectId
import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from pwdlib import PasswordHash
from pydantic import BaseModel, EmailStr, Field
from pymongo.errors import DuplicateKeyError

from .config import settings
from .db import db
from .ratelimit import rate_limit

router = APIRouter(prefix="/auth", tags=["auth"])
hasher = PasswordHash.recommended()


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


def start_session(res: Response, user_id: str):
    exp = datetime.now(timezone.utc) + timedelta(days=7)
    token = jwt.encode(
        {"sub": user_id, "exp": exp}, settings.jwt_secret, algorithm="HS256"
    )
    res.set_cookie(
        "session",
        token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=7 * 86400,
    )


def current_user(session: str | None = Cookie(None)) -> str:
    try:
        return jwt.decode(
            session or "", settings.jwt_secret, algorithms=["HS256"]
        )["sub"]
    except jwt.PyJWTError:
        raise HTTPException(401, "Please sign in")


@router.post(
    "/register",
    status_code=201,
    dependencies=[Depends(rate_limit("register", limit=5, window_seconds=60))],
)
async def register(body: Credentials, res: Response):
    try:
        result = await db.users.insert_one(
            {
                "email": body.email.lower(),
                "passwordHash": hasher.hash(body.password),
                "createdAt": datetime.now(timezone.utc),
            }
        )
    except DuplicateKeyError:
        raise HTTPException(409, "Email already registered")
    start_session(res, str(result.inserted_id))
    return {"id": str(result.inserted_id), "email": body.email.lower()}


@router.post(
    "/login",
    dependencies=[Depends(rate_limit("login", limit=10, window_seconds=60))],
)
async def login(body: Credentials, res: Response):
    user = await db.users.find_one({"email": body.email.lower()})
    if not user or not hasher.verify(body.password, user["passwordHash"]):
        raise HTTPException(401, "Wrong email or password")
    start_session(res, str(user["_id"]))
    return {"id": str(user["_id"]), "email": user["email"]}


@router.post("/logout", status_code=204)
async def logout(res: Response):
    res.delete_cookie(
        "session", httponly=True, samesite="lax", secure=settings.cookie_secure
    )


@router.get("/me")
async def me(user_id: str = Depends(current_user)):
    if ObjectId.is_valid(user_id):
        user = await db.users.find_one(
            {"_id": ObjectId(user_id)}, {"passwordHash": 0}
        )
        if user:
            return {"id": str(user["_id"]), "email": user["email"]}
    raise HTTPException(401, "Please sign in")
