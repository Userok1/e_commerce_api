from fastapi import HTTPException
import jwt
import os
from datetime import timedelta, datetime
from sqlalchemy import select, insert, delete, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession
import argon2
import aiohttp
import logging
from typing import Any, Sequence
import json

from setup import setup
from .schemas import SignupSchema, ProductSchema, UserSchema, ProductInDBScheme, UserSchemaInDB
from .models import UserOrm, ShoppingCartOrm, ProductOrm
from .exceptions import ProductNotFoundError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

hasher = argon2.PasswordHasher()


def create_access_token(data: dict) -> str:
    try:
        payload = data.copy()
        expire_at = os.getenv("JWT_TOKEN_EXPIRE_AT")
        if expire_at:
            expire_at = timedelta(minutes=float(expire_at))
            payload.update({"exp": datetime.now() + expire_at})
        else:
            payload.update({"exp": datetime.now() + timedelta(minutes=30)})
        token = jwt.encode(payload, setup.JWT_TOKEN_PRIVATE_KEY, "HS256") 
        return token
    except jwt.exceptions.PyJWTError:
        raise
    

async def get_user(email: str, db: async_sessionmaker[AsyncSession]) -> UserOrm | None:
    async with db() as session:
        async with session.begin():
            select_stmt = select(UserOrm).where(UserOrm.email == email)
            user = (await session.execute(select_stmt)).scalars().first()
            return user
        

def verify_password(hashed_password: str, password: str) -> bool:
    return hasher.verify(hashed_password, password)
    

async def add_user(credentials: SignupSchema, db: async_sessionmaker[AsyncSession]) -> None:
    credentials.password = hasher.hash(credentials.password)
    user_in_db = UserOrm(**credentials.model_dump())
    async with db() as session:
        async with session.begin():
            session.add(user_in_db)
            

async def retrieve_product_price(product: ProductInDBScheme) -> float:
    url = f"https://api.stripe.com/v1/prices/{product.default_price}"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Bearer {setup.STRIPE_PRIVATE_KEY}",
    }
    logger.info("Requesting the price of the product")
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as price_response:
            price_response.raise_for_status()
            logger.info(f"Response status code: {price_response.status}")
            price_from_stripe = await price_response.json()
            return price_from_stripe['unit_amount'] / 100


async def retrieve_product_from_stripe(product: ProductSchema) -> ProductInDBScheme:
    url = f"https://api.stripe.com/v1/products/{product.product_stripe_id}"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Bearer {setup.STRIPE_PRIVATE_KEY}"
    }
    logger.info("Requesting a stripe products for retrieval")
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as product_response:
            product_response.raise_for_status()
            logger.info(f"Response's status code: {product_response.status}")
            product_from_stripe = await product_response.json()
            logger.info(f"Product's name: {product_from_stripe['name']}")
            logger.info(f"Product's description: {product_from_stripe['description']}")
            logger.info(f"Product's price: {product_from_stripe['default_price']}")
            product_obj = ProductInDBScheme(
                product_stripe_id=product_from_stripe['id'],
                name=product_from_stripe['name'],
                description=product_from_stripe['description'],
                default_price=product_from_stripe['default_price'],
            )
            return product_obj
        

async def get_product(
    product: ProductSchema,
    db: async_sessionmaker[AsyncSession],
) -> ProductOrm | None:
    async with db() as session:
        async with session.begin():
            prod_select_stmt = select(ProductOrm).where(ProductOrm.product_stripe_id == product.product_stripe_id)
            return (await session.execute(prod_select_stmt)).scalars().first()


async def add_product_to_cart(
    product: ProductSchema,
    user: UserSchema,
    db: async_sessionmaker[AsyncSession],
) -> ProductOrm | None:
    user_in_db = await get_user(user.email, db)
    product_in_db = await get_product(product, db)
    product_in_shopping_cart = ShoppingCartOrm(user=user_in_db, product_id=product_in_db.id)
    async with db() as session:
        async with session.begin():
            session.add(product_in_shopping_cart)
            return product_in_db
        

async def delete_product_from_cart(
    product: ProductSchema,
    user: UserSchema,
    db: async_sessionmaker[AsyncSession],
) -> None:
    user_in_db = await get_user(user.email, db)
    product_in_db = await get_product(product, db)
    async with db() as session:
        async with session.begin():
            prod_select_stmt = select(ShoppingCartOrm).where(
                and_(
                    ShoppingCartOrm.user_id == user_in_db.id,
                    ShoppingCartOrm.product_id == product_in_db.id,
                )
            )
            prod_in_shopping_cart = (await session.execute(prod_select_stmt)).scalars().first()
            if not prod_in_shopping_cart:
                raise ProductNotFoundError("Product not found in db")
            del_prod_from_shopping_cart = delete(ShoppingCartOrm).where(ShoppingCartOrm.id == prod_in_shopping_cart.id)
            await session.execute(del_prod_from_shopping_cart)
            
            

async def get_user_cart(
    user: UserSchema,
    db: async_sessionmaker[AsyncSession],
) -> Sequence[ShoppingCartOrm] | None:
    user_in_db = await get_user(user.email, db)
    async with db() as session:
        async with session.begin():
            sc_select_stmt = select(ShoppingCartOrm).where(ShoppingCartOrm.user_id == user_in_db.id)
            cart_in_db = (await session.execute(sc_select_stmt)).scalars().all()
            return cart_in_db
        

async def create_stripe_checkout_session(products_prices_lst: dict[str, int] | None) -> str | None:
    if not products_prices_lst:
        logger.warning("No products provided")
        return None
    
    logger.info(f"{create_stripe_checkout_session.__name__}: List of products: {products_prices_lst}")

    url = "https://api.stripe.com/v1/checkout/sessions"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Bearer {setup.STRIPE_PRIVATE_KEY}"
    }

    payload = {
        "success_url": "http://localhost:8000/success",
        "mode": "payment"
    }

    for i, (price, quantity) in enumerate(products_prices_lst.items()):
        payload[f"line_items[{i}][price]"] = price
        payload[f"line_items[{i}][quantity]"] = quantity

    logger.info(f"Formed payload: {payload}")
    logger.info(f"Key Stripe: {setup.STRIPE_PRIVATE_KEY[:10]}")
    logger.info(f"Starting request for creation of checkout session")

    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(url, headers=headers, data=payload) as cs_response:
                response_text = await cs_response.text()
                logger.info(f"Status code: {cs_response.status}")
                logger.info(f"Response headers: {dict(cs_response.headers)}")
                logger.info(f"Response body: {response_text}")
                
                if cs_response.status != 200:
                    logger.error(f"Response Stripe body: {response_text}")
                    cs_response.raise_for_status()

                response_info = json.loads(response_text)
                return response_info.get('url')
        except aiohttp.ClientError as e:
            logger.error(f"HTTP request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return None
        

async def payment(
    cart: Sequence[ShoppingCartOrm],
    db: async_sessionmaker[AsyncSession],
) -> str | None:
    _func_name = f"(func: {payment.__name__})"
    logger.info(f"{_func_name}: Goods amount in cart: {len(cart)}")
    logger.info(f"{_func_name}: Request for creating checkout session")
    async with db() as session:
        async with session.begin():
            products_prices_lst = dict()
            for sc_item in cart:
                prod_select_stmt = select(ProductOrm).where(ProductOrm.id == sc_item.product_id)
                product_price = (await session.execute(prod_select_stmt)).scalars().first()
                products_prices_lst[product_price.default_price] = products_prices_lst.get(product_price.default_price, 0) + 1
            logger.info(f"{_func_name}: Наполненность словаря products_prices_lst: {len(products_prices_lst)}")

    url_for_checkout_session: str | None = await create_stripe_checkout_session(products_prices_lst)

    return url_for_checkout_session