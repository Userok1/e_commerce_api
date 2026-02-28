from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
from typing import Annotated
import jwt

from .utils import get_user
from .database import get_db
from .schemas import UserSchema
from .models import UserOrm
from setup import setup

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[async_sessionmaker[AsyncSession], Depends(get_db)],
) -> UserSchema:
    user_data = jwt.decode(token, setup.JWT_TOKEN_PRIVATE_KEY, algorithms=[setup.JWT_TOKEN_ALGORITHM]) 
    user_in_db: UserOrm | None = await get_user(user_data["sub"], db)
    if not user_in_db:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = UserSchema(name=user_in_db.username, email=user_in_db.email)
    return user