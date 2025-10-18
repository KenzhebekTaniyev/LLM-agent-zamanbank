from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from db import get_db
from models import User
from pydantic import BaseModel

router = APIRouter(prefix="", tags=["Auth"])


# -----------------------------
# 🧾 Pydantic Schemas
# -----------------------------
class RegisterRequest(BaseModel):
    name: str
    login: str
    password: str
    phone: str | None = None


class LoginRequest(BaseModel):
    login: str
    password: str


# -----------------------------
# 🧍 Register new user
# -----------------------------
@router.post("/register")
async def register_user(data: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """
    Registers a new user if login not taken.
    """
    result = await db.execute(select(User).filter_by(login=data.login))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=400, detail="Login already exists")

    new_user = User(
        name=data.name,
        login=data.login,
        password=data.password,
        phone=data.phone or "",
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return {
        "message": "✅ User registered successfully",
        "user_id": new_user.id,
        "login": new_user.login,
    }


# -----------------------------
# 🔐 Login
# -----------------------------
@router.post("/login")
async def login_user(data: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)):
    """
    Verifies credentials and sets a secure cookie (user_id).
    """
    result = await db.execute(
        select(User).filter_by(login=data.login, password=data.password)
    )
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid login or password")

    # ✅ Set a secure HTTP-only cookie
    response.set_cookie(
        key="user_id",
        value=str(user.id),
        httponly=True,
        samesite="None",   # allow cross-site cookies
        secure=False,      # True if HTTPS (for prod)
        max_age=3600,
    )
    
    return {"message": "✅ Logged in", "user_id": user.id}


# -----------------------------
# 🚪 Logout
# -----------------------------
@router.post("/logout")
async def logout_user(response: Response):
    """
    Deletes the auth cookie to log the user out.
    """
    response.delete_cookie("user_id")
    return {"message": "👋 Logged out"}


# -----------------------------
# 👤 Current user info
# -----------------------------
@router.get("/me")
async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)):
    """
    Reads `user_id` from cookies and returns user info from DB.
    """
    user_id = request.cookies.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not logged in")

    result = await db.execute(select(User).filter_by(id=int(user_id)))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {"id": user.id, "name": user.name, "login": user.login}
