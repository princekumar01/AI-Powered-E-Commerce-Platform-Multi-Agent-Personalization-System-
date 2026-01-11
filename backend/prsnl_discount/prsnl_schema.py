from datetime import datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Integer, Float, DateTime, Text, Boolean, JSON
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"
    __table_args__ = {'schema': 'ecommerce'}

    sku: Mapped[str] = mapped_column("sku", String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    brand: Mapped[str | None] = mapped_column(String, nullable=True)
    category: Mapped[str] = mapped_column(String, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    tags: Mapped[str | None] = mapped_column(String, nullable=True)
    stock_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str | None] = mapped_column(String, nullable=True)
    last_sold: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class User(Base):
    __tablename__ = "users"
    __table_args__ = {'schema': 'ecommerce'}

    user_id: Mapped[int] = mapped_column("user_id", Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    loyalty_tier: Mapped[str | None] = mapped_column(String, nullable=True)
    total_spent: Mapped[float | None] = mapped_column(Float, nullable=True)
    shipping_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    mobile_number: Mapped[str | None] = mapped_column(Text, nullable=True)


class UserInteraction(Base):
    __tablename__ = "user_interactions"
    __table_args__ = {'schema': 'ecommerce'}

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    product_id: Mapped[str | None] = mapped_column(String, nullable=True)
    interaction_type: Mapped[str | None] = mapped_column(String, nullable=True)
    timestamp: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class UserPurchase(Base):
    __tablename__ = "user_purchases"
    __table_args__ = {'schema': 'ecommerce'}

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False)
    product_id: Mapped[str] = mapped_column(String, nullable=False)
    quantity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    timestamp: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class StakeholderDiscount(Base):
    __tablename__ = "stakeholder_discounts"
    __table_args__ = {'schema': 'ecommerce'}

    discount_id: Mapped[int] = mapped_column("discount_id", Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    rule_type: Mapped[str] = mapped_column(String, nullable=False)
    scope_type: Mapped[str] = mapped_column(String, nullable=False)
    scope_value: Mapped[str | None] = mapped_column(String, nullable=True)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    min_cart_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    max_discount: Mapped[float | None] = mapped_column(Float, nullable=True)
    start_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    end_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    active: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class PaymentOffer(Base):
    __tablename__ = "payment_offers"
    __table_args__ = {'schema': 'ecommerce'}

    payment_offers_id: Mapped[int] = mapped_column("payment_offers_id", Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    method_type: Mapped[str] = mapped_column(String, nullable=False)
    offer_type: Mapped[str] = mapped_column(String, nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    min_cart_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    max_discount: Mapped[float | None] = mapped_column(Float, nullable=True)
    start_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    end_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    active: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class UserSearchHistory(Base):
    __tablename__ = "user_search_history"
    __table_args__ = {'schema': 'ecommerce'}

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer)
    search_text: Mapped[str] = mapped_column(Text)
    search_count: Mapped[int] = mapped_column(Integer, default=1)
    last_searched_at: Mapped[datetime] = mapped_column(DateTime)


class AuditLog(Base):
    __tablename__ = "audit_log"
    __table_args__ = {'schema': 'ecommerce'}

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    userid: Mapped[int | None] = mapped_column("userid", Integer, nullable=True)
    action: Mapped[str | None] = mapped_column(String, nullable=True)
    agent: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str | None] = mapped_column(String, nullable=True)
    timestamp: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    log_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    supervised_by: Mapped[str | None] = mapped_column(String, nullable=True)
    additional_info: Mapped[str | None] = mapped_column(Text, nullable=True)
    ipaddress: Mapped[str | None] = mapped_column("ipaddress", String, nullable=True)


# Pydantic Models for Request/Response

class ProductSearchRequest(BaseModel):
    query: str = Field(..., description="Search query for products")
    user_id: Optional[int] = Field(None, description="Optional user ID to personalize suggestions")
    
class ProductCategoryRequest(BaseModel):
    category: str = Field(..., description="Category name")
    user_id: Optional[int] = Field(None, description="Optional user ID to track interaction")

class ProductPriceRequest(BaseModel):
    min_price: float = Field(..., description="Minimum price")
    max_price: float = Field(..., description="Maximum price")
    user_id: Optional[int] = Field(None, description="Optional user ID to track interaction")

class ProductSKURequest(BaseModel):
    sku: str = Field(..., description="Product SKU")
    user_id: Optional[int] = Field(None, description="Optional user ID to track interaction")

class InteractionRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_sku: str = Field(..., description="Product SKU")
    interaction_type: str = Field(..., description="Interaction type: view, cart_add, purchase")

class RecommendationRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    top_k: int = Field(default=5, description="Number of recommendations")
    recommendation_type: str = Field(default="hybrid", description="Type: collaborative, content, hybrid")

class CartItem(BaseModel):
    sku: str = Field(..., description="Product SKU")
    quantity: int = Field(default=1, description="Quantity")

class DiscountRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    cart_items: List[CartItem] = Field(..., description="Cart items")
    payment_method_type: Optional[str] = Field(None, description="Payment method: card, upi, wallet")

class ApplyDiscountRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    cart_items: List[CartItem] = Field(..., description="Cart items")
    payment_method_type: Optional[str] = Field(None, description="Payment method")
    selected_discounts: Optional[Dict[str, Any]] = Field(None, description="Selected discount IDs by type")