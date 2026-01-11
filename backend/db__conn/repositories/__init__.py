"""
Repository exports for easy importing.
"""
from .base_repository import BaseRepository
from .product_repository import ProductRepository
from .user_repository import UserRepository
from .interaction_repository import InteractionRepository, PurchaseRepository
from .discount_repository import StakeholderDiscountRepository, PaymentOfferRepository
from .search_history_repository import SearchHistoryRepository

__all__ = [
    'BaseRepository',
    'ProductRepository',
    'UserRepository',
    'InteractionRepository',
    'PurchaseRepository',
    'StakeholderDiscountRepository',
    'PaymentOfferRepository',
    'SearchHistoryRepository',
]
