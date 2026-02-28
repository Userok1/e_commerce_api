from fastapi import APIRouter, Depends, HTTPException, status
from typing import Annotated, Any
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from .models import ProductOrm
from .utils import add_product_to_cart, delete_product_from_cart, retrieve_product_price
from .database import get_db
from .dependencies import get_current_user
from .schemas import ProductSchema, ProductSchemaReturn, UserSchema, ProductInDBScheme
from .exceptions import ProductNotFoundError

router = APIRouter()


@router.post("/products", response_model=ProductSchemaReturn, status_code=status.HTTP_201_CREATED)
async def add_product(
    product: ProductSchema,
    user: Annotated[UserSchema, Depends(get_current_user)],
    db: Annotated[async_sessionmaker[AsyncSession], Depends(get_db)],
) -> Any:
    product_in_db: ProductOrm | None = await add_product_to_cart(product, user, db)
    if product_in_db:
        product_info = ProductInDBScheme(
            product_stripe_id=product_in_db.product_stripe_id,
            name=product_in_db.name,
            description=product_in_db.description,
            default_price=product_in_db.default_price,
        )
        product_price = await retrieve_product_price(product_info)
        return {
            "name": product_info.name,
            "description": product_info.description,
            "price": product_price
        }
    else:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )
        

@router.delete("/products/{product_stripe_id}")
async def remove_product(
    product: ProductSchema,
    user: Annotated[UserSchema, Depends(get_current_user)],
    db: Annotated[async_sessionmaker[AsyncSession], Depends(get_db)],
):
    try:
        await delete_product_from_cart(product, user, db)
    except ProductNotFoundError as e:
        raise HTTPException(
            status_code=404,
            detail=e
        )
    return {"msg": "Product deleted successfully"}