from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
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
from src.routes import router as endpoints_router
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
        logger.info("Creating of users, shopping_cart and payments tables")
        await session.run_sync(Base.metadata.create_all) 

        yield
        
        logger.info("Dropping of users, shopping_cart and payments tables")
        await session.run_sync(
            Base.metadata.drop_all,
            tables=[UserOrm.__table__, ShoppingCartOrm.__table__, PaymentOrm.__table__],
        )
    
    logger.info("Disposal of database engine w/ engine.dispose()")
    await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"]
# )
app.include_router(auth_router)
app.include_router(endpoints_router)

# templates = Jinja2Templates(directory="templates")


# @app.get("/signup", response_class=HTMLResponse)
# async def signup(request: Request):
#     return templates.TemplateResponse(
#         request=request,
#         name="signup.html"
#     )
    

# @app.get("/login", response_class=HTMLResponse)
# async def login(request: Request):
#     return templates.TemplateResponse(
#         request=request,
#         name="login.html"
#     )


@app.get("/success", response_class=HTMLResponse)
async def return_success_page():
    return """
    <html>
        <head>
            <title>Some HTML in here</title>
        </head>
        <body>
            <h1>Look ma! HTML!</h1>
        </body>
    </html>
    """


# @app.get("/", response_class=HTMLResponse)
# async def root(request: Request):
#     return templates.TemplateResponse(
#         request=request,
#         name='index.html'
#     )
    

# @app.get("/cart.html", response_class=HTMLResponse)
# async def cart(request: Request):
#     return templates.TemplateResponse(
#         request=request,
#         name='cart.html'
#     )


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)