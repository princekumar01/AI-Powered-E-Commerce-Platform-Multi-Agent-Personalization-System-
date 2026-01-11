import { Star, ShoppingCart, Heart } from 'lucide-react';
import { Product } from '../types/product';

interface ProductCardProps {
  product: Product;
  onProductClick: (product: Product) => void;
  onAddToCart?: (product: Product) => void;
  onToggleFavorite?: (product: Product) => void;
  isFavorite?: boolean;
  isCompact?: boolean;
  showAddToCart?: boolean;
}

export function ProductCard({ product, onProductClick, onAddToCart, onToggleFavorite, isFavorite = false, isCompact = false, showAddToCart = true }: ProductCardProps) {
  const averageRating = product.reviews.length > 0
    ? product.reviews.reduce((sum, review) => sum + review.rating, 0) / product.reviews.length
    : product.rating;

  return (
    <div className={`bg-white rounded-lg shadow-md overflow-hidden hover:shadow-xl transition-all group ${isCompact ? 'w-32' : ''}`}>
      {/* Product Image */}
      <div
        onClick={() => onProductClick(product)}
        className={`overflow-hidden bg-gray-100 cursor-pointer relative ${isCompact ? 'aspect-square' : 'aspect-[4/3]'}`}
      >
        {product.discount && (
          <div className="absolute top-2 left-2 bg-red-500 text-white px-2 py-1 rounded-md z-10 text-sm">
            {product.discount}% OFF
          </div>
        )}
        {onToggleFavorite && (
          <button
            onClick={(e) => {
              e.stopPropagation();
              onToggleFavorite(product);
            }}
            className="absolute top-2 right-2 p-2 bg-white rounded-full shadow-md hover:bg-gray-50 transition-colors z-10"
          >
            <Heart className={`w-4 h-4 ${isFavorite ? 'fill-red-500 text-red-500' : 'text-gray-400'}`} />
          </button>
        )}
        <img
          src={product.image}
          alt={product.name}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
        />
      </div>

      {/* Product Info */}
      <div className={isCompact ? "p-2" : "p-4"}>
        <p className={`text-gray-500 mb-1 ${isCompact ? 'text-xs' : 'text-sm'}`}>{product.category}</p>
        <h3
          onClick={() => onProductClick(product)}
          className={`mb-2 cursor-pointer hover:text-blue-600 transition-colors line-clamp-2 ${isCompact ? 'text-sm' : ''}`}
        >
          {product.name}
        </h3>

        {/* Rating */}
        <div className="flex items-center gap-2 mb-2">
          <div className="flex items-center gap-1">
            <Star className={`fill-yellow-400 text-yellow-400 ${isCompact ? 'w-3 h-3' : 'w-4 h-4'}`} />
            <span className={`text-sm ${isCompact ? 'text-xs' : ''}`}>{averageRating.toFixed(1)}</span>
          </div>
          <span className={`text-gray-500 ${isCompact ? 'text-xs' : 'text-sm'}`}>({product.reviews.length} reviews)</span>
        </div>

        {/* Price */}
        <div className="flex items-center gap-2 mb-3">
          <p className={`text-blue-600 ${isCompact ? 'text-sm' : ''}`}>
            {product.currency === 'INR' ? '₹' : '$'}{product.price.toFixed(2)}
          </p>
          {product.originalPrice && (
            <p className={`text-gray-400 line-through ${isCompact ? 'text-xs' : 'text-sm'}`}>
              {product.currency === 'INR' ? '₹' : '$'}{product.originalPrice.toFixed(2)}
            </p>
          )}
        </div>

        {/* Stock Status */}
        <p className={`mb-3 ${product.inStock ? 'text-green-600' : 'text-red-600'} ${isCompact ? 'text-xs' : 'text-sm'}`}>
          {product.inStock ? `In Stock (${product.stockQuantity})` : 'Out of Stock'}
        </p>

        {/* Add to Cart Button */}
        {showAddToCart && onAddToCart && (
          <button
            onClick={(e) => {
              e.stopPropagation();
              onAddToCart(product);
            }}
            disabled={!product.inStock}
            className={`w-full py-2 rounded-lg transition-colors flex items-center justify-center gap-2 ${
              product.inStock
                ? 'bg-blue-600 text-white hover:bg-blue-700'
                : 'bg-gray-300 text-gray-500 cursor-not-allowed'
            } ${isCompact ? 'text-xs py-1' : ''}`}
          >
            <ShoppingCart className={`${isCompact ? 'w-3 h-3' : 'w-4 h-4'}`} />
            Add to Cart
          </button>
        )}
      </div>
    </div>
  );
}
