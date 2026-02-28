from pydantic import BaseModel, Field
from datetime import datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    

class SignupSchema(BaseModel):
    username: str = Field(default="", examples=["alex"])
    email: str = Field(default="", examples=["alex@example.com"])
    password: str = Field(default="", examples=["123"])
    

class UserSchema(BaseModel):
    name: str
    email: str
    

class UserSchemaInDB(UserSchema):
    password: str
    

class ProductSchema(BaseModel):
    product_stripe_id: str
    

class ProductSchemaReturn(BaseModel):
    name: str
    description: str
    price: int


class ProductInDBScheme(ProductSchema):
    name: str
    description: str
    default_price: str