from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy import Connection, Table
from sqlalchemy.orm import Session
import uvicorn
import logging
from contextlib import asynccontextmanager
from typing import Annotated

from src.database import engine, Base, get_db
from src.dependencies import get_current_user
from src.schemas import UserSchema
from src.auth import router as auth_router
from src.routes import router as endpointers_router
from src.models import UserOrm, ShoppingCartOrm, PaymentOrm

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)




@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as session:
        # await session.run_sync(Base.metadata.drop_all) 
        logger.info("Dropping of users, shopping_cart and payments tables")
        await session.run_sync(
            Base.metadata.drop_all,
            tables=[UserOrm.__table__, ShoppingCartOrm.__table__, PaymentOrm.__table__],
        )
        logger.info("Creating of users, shopping_cart and payments tables")
        await session.run_sync(Base.metadata.create_all) 

    yield
    
    logger.info("Disposal of database engine w/ engine.dispose()")
    await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.mount("/ecommerce_shop", StaticFiles(directory="ecommerce_shop"), name="ecommerce_shop")
app.include_router(auth_router)
app.include_router(endpointers_router)

templates = Jinja2Templates(directory="ecommerce_shop")


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse(
        request=request, name="index.html"
    )


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)