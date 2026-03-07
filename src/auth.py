from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from typing import Annotated
from argon2.exceptions import Argon2Error
import logging

from .models import UserOrm
from .database import get_db
from .schemas import Token, SignupSchema
from .utils import add_user, create_access_token, get_user, verify_password

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


router = APIRouter()


@router.post("/login", response_model=Token)
async def login(
    user_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[async_sessionmaker[AsyncSession], Depends(get_db)]
):
    http_unathorized_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        user = await get_user(user_data.username, db)
        if not user:
            raise http_unathorized_error
        try:
            verify_password(user.password, user_data.password)
        except Argon2Error as e:
            logger.error(f"Error of password verification w/ argon2: {e}")
            raise http_unathorized_error
        data = {"sub": user_data.username}
        access_token = create_access_token(data)
        return {"access_token": access_token, "token_type": "bearer"}
    except Exception:
        raise
    

@router.post("/signup")
async def signup(
    credentials: SignupSchema,
    db: Annotated[async_sessionmaker[AsyncSession], Depends(get_db)],
) -> dict:
    user_in_db: UserOrm | None = await get_user(credentials.email, db)
    if user_in_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists",
        )
    
    await add_user(credentials, db)
    return {"msg": "User created successfully"} 