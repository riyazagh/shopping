from typing import List, Optional
from pydantic import BaseModel


class PriceRange(BaseModel):
    min: str
    max: str
    currency: str


class Variant(BaseModel):
    variant_id: str
    title: str
    price: str
    currency: str
    image_url: str
    available: bool


class Product(BaseModel):
    product_id: str
    title: str
    description: str
    url: str
    image_url: str
    price_range: PriceRange
    product_type: str
    tags: List[str]
    variants: List[Variant]


class Products(BaseModel):
    products: List[Product]


class SuggestedPrompts(BaseModel):
    type: str
    payload: List[str]


class OutputSchema(BaseModel):
    message: str
    products: Products
    suggestedPrompts: SuggestedPrompts
