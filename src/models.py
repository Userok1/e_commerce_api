from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime

from .database import Base


class UserOrm(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str]
    
    shopping_cart: Mapped[list["ShoppingCartOrm"]] = relationship(
        back_populates="user",
        lazy="selectin",
    )
    

class ShoppingCartOrm(Base):
    __tablename__ = "shopping_cart"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"))
    
    user: Mapped[UserOrm] = relationship(
        back_populates="shopping_cart",
    )
    

class ProductOrm(Base):
    __tablename__ = "products"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    product_stripe_id: Mapped[str]
    name: Mapped[str]
    description: Mapped[str]
    default_price: Mapped[str]


class PaymentOrm(Base):
    __tablename__ = "payments"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str]
    product_name: Mapped[str]
    product_price: Mapped[int]
    transaction_date: Mapped[datetime]