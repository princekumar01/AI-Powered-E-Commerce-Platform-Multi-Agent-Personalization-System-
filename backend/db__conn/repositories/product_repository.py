"""
Product repository for database operations.
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_
from prsnl_discount.prsnl_schema import Product
from db__conn.repositories.base_repository import BaseRepository


class ProductRepository(BaseRepository[Product]):
    """Repository for Product entity."""
    
    def __init__(self, session: Session):
        super().__init__(Product, session)
    
    def get_by_sku(self, sku: str) -> Optional[Product]:
        """Get product by SKU."""
        return self.session.query(Product).filter(Product.sku == sku).first()
    
    def get_by_category(self, category: str) -> List[Product]:
        """Get all products in a category."""
        return self.session.query(Product).filter(Product.category == category).all()
    
    def get_by_brand(self, brand: str) -> List[Product]:
        """Get all products by brand."""
        return self.session.query(Product).filter(Product.brand == brand).all()
    
    def get_by_price_range(self, min_price: float, max_price: float) -> List[Product]:
        """Get products within a price range."""
        return self.session.query(Product).filter(
            Product.price >= min_price,
            Product.price <= max_price
        ).all()
    
    def search_by_keyword(self, keyword: str, limit: int = 50) -> List[Product]:
        """Search products by keyword in name, description, or tags."""
        search_pattern = f"%{keyword}%"
        return self.session.query(Product).filter(
            or_(
                Product.name.ilike(search_pattern),
                Product.description.ilike(search_pattern),
                Product.tags.ilike(search_pattern),
                Product.brand.ilike(search_pattern)
            )
        ).limit(limit).all()
    
    def update_price(self, sku: str, new_price: float, actor: Optional[str] = None) -> Optional[Product]:
        """Update product price."""
        product = self.get_by_sku(sku)
        if not product:
            return None
        
        old_price = product.price
        product.price = new_price
        self.session.commit()
        self.session.refresh(product)
        
        self._log_audit(
            action="update_price",
            entity_type="products",
            entity_id=sku,
            actor=actor,
            payload_summary={"old_price": old_price, "new_price": new_price}
        )
        
        return product
    
    def get_all_categories(self) -> List[str]:
        """Get list of all unique categories."""
        result = self.session.query(Product.category).distinct().all()
        return [r[0] for r in result if r[0]]
    
    def get_all_brands(self) -> List[str]:
        """Get list of all unique brands."""
        result = self.session.query(Product.brand).distinct().all()
        return [r[0] for r in result if r[0]]
    
    def to_dict(self, product: Product) -> Dict[str, Any]:
        """Convert product to dictionary with real-time stock."""
        tags = []
        if product.tags:
            tags = [t.strip() for t in product.tags.split('|') if t.strip()]
        
        # Get real-time stock from database
        from db__conn.session import get_connection
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT stock_quantity FROM ecommerce.products WHERE sku = %s", (product.sku,))
            stock_result = cursor.fetchone()
            current_stock = stock_result[0] if stock_result else product.stock_quantity
            cursor.close()
            conn.close()
        except Exception:
            current_stock = product.stock_quantity
        
        return {
            "sku": product.sku,
            "name": product.name,
            "brand": product.brand,
            "category": product.category,
            "price": float(product.price),
            "currency": "INR",
            "description": product.description,
            "tags": tags,
            "stock_quantity": current_stock,
            "inStock": current_stock > 0,
            "status": product.status,
            "last_sold": product.last_sold.isoformat() if product.last_sold else None,
            "created_at": product.created_at.isoformat() if product.created_at else None,
            "updated_at": product.updated_at.isoformat() if product.updated_at else None,
        }
