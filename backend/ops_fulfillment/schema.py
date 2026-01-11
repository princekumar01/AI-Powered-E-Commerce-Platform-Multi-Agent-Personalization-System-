from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class OrderItem(BaseModel):
    product_id: int
    sku_id: Optional[int] = None
    quantity: int


class CreateOrder(BaseModel):
    order_id: int
    user_id: int
    shipping_address: str
    items: List[OrderItem]
    order_date: Optional[datetime] = None


class ReturnRequest(BaseModel):
    order_id: int
    reason: str
