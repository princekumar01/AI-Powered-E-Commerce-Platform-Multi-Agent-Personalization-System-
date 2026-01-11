import { ArrowLeft, Star, ShoppingCart, Plus, Minus, Heart } from 'lucide-react';
import { useState } from 'react';
import { Product } from '../types/product';
import { FeedbackSection } from './FeedbackSection';
import { RecommendationSection } from './RecommendationSection';

// Helper function to format price with rupee symbol
const formatPrice = (price: number): string => {
  return `₹${price.toFixed(2)}`;
};

// Helper function to calculate and format savings
const formatSavings = (originalPrice: number, currentPrice: number): string => {
  const savings = originalPrice - currentPrice;
  return `Save ₹${savings.toFixed(2)}`;
};

interface ProductDetailPageProps {
  product: Product;
  recommendations: Product[];
  onBack: () => void;
  onAddToCart: (product: Product, quantity: number, selectedColor?: string, selectedSize?: string) => void;
  onProductClick: (product: Product) => void;
  onAddToCartQuick: (product: Product) => void;
  onToggleFavorite: (product: Product) => void;
  isFavorite: boolean;
  onBuyNow: (product: Product, quantity: number, selectedColor?: string, selectedSize?: string) => void;
  onSubmitReview: (productId: number, rating: number, comment: string) => void;
  isLoggedIn: boolean;
  viewedProducts?: Set<string>;
  isLoadingRecommendations?: boolean;
}

export function ProductDetailPage({
  product,
  recommendations,
  onBack,
  onAddToCart,
  onProductClick,
  onAddToCartQuick,
  onToggleFavorite,
  isFavorite,
  onBuyNow,
  onSubmitReview,
  isLoggedIn,
  viewedProducts = new Set(),
  isLoadingRecommendations = false,
}: ProductDetailPageProps) {
  const [quantity, setQuantity] = useState(1);
  const [selectedColor, setSelectedColor] = useState(product.colors?.[0] || '');
  const [selectedSize, setSelectedSize] = useState(product.sizes?.[0] || '');

  const averageRating = product.reviews.length > 0
    ? product.reviews.reduce((sum, review) => sum + review.rating, 0) / product.reviews.length
    : product.rating;

  const handleAddToCart = () => {
    onAddToCart(product, quantity, selectedColor, selectedSize);
  };

  const handleBuyNow = () => {
    onBuyNow(product, quantity, selectedColor, selectedSize);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Back Button */}
      <div className="bg-white border-b sticky top-0 z-20">
        <div className="max-w-7xl mx-auto px-4 py-3">
          <button
            onClick={onBack}
            className="flex items-center gap-2 text-gray-600 hover:text-blue-600 transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
            Back to Products
          </button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Product Details Section */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Product Image */}
            <div className="aspect-square overflow-hidden rounded-lg bg-gray-100 relative">
              {product.discount && (
                <div className="absolute top-4 left-4 bg-red-500 text-white px-3 py-2 rounded-md z-10">
                  {product.discount}% OFF
                </div>
              )}
              <img
                src={product.image}
                alt={product.name}
                className="w-full h-full object-cover"
              />
            </div>

            {/* Product Info */}
            <div className="space-y-4">
              <div>
                <p className="text-gray-500 mb-1">{product.category}</p>
                <h1 className="mb-2">{product.name}</h1>
                <p className="text-gray-600 mb-3">{product.brand}</p>

                {/* Rating */}
                <div className="flex items-center gap-2 mb-4">
                  <div className="flex items-center gap-1">
                    <Star className="w-5 h-5 fill-yellow-400 text-yellow-400" />
                    <span>{averageRating.toFixed(1)}</span>
                  </div>
                  <span className="text-gray-500">({product.reviews.length} reviews)</span>
                </div>

                {/* Price */}
                <div className="flex items-center gap-3 mb-4">
                  <p className="text-blue-600">{formatPrice(product.price)}</p>
                  {product.originalPrice && (
                    <>
                      <p className="text-gray-400 line-through">
                        {formatPrice(product.originalPrice)}
                      </p>
                      <span className="text-green-600">
                        {formatSavings(product.originalPrice, product.price)}
                      </span>
                    </>
                  )}
                </div>

                {/* Stock Status */}
                <p className={`mb-4 ${product.inStock ? 'text-green-600' : 'text-red-600'}`}>
                  {product.inStock ? `In Stock (${product.stockQuantity} available)` : 'Out of Stock'}
                </p>
              </div>

              {/* Description */}
              <div>
                <h3 className="mb-2">Description</h3>
                <p className="text-gray-600">{product.description}</p>
              </div>

              {/* Features */}
              <div>
                <h3 className="mb-2">Features</h3>
                <ul className="list-disc list-inside space-y-1">
                  {product.features.map((feature, index) => (
                    <li key={index} className="text-gray-600">{feature}</li>
                  ))}
                </ul>
              </div>

              {/* Color Selection */}
              {product.colors && product.colors.length > 0 && (
                <div>
                  <h3 className="mb-2">Select Color</h3>
                  <div className="flex gap-2 flex-wrap">
                    {product.colors.map((color) => (
                      <button
                        key={color}
                        onClick={() => setSelectedColor(color)}
                        className={`px-4 py-2 rounded-lg border-2 transition-colors ${
                          selectedColor === color
                            ? 'border-blue-600 bg-blue-50 text-blue-600'
                            : 'border-gray-300 hover:border-gray-400'
                        }`}
                      >
                        {color}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {/* Size Selection */}
              {product.sizes && product.sizes.length > 0 && (
                <div>
                  <h3 className="mb-2">Select Size</h3>
                  <div className="flex gap-2 flex-wrap">
                    {product.sizes.map((size) => (
                      <button
                        key={size}
                        onClick={() => setSelectedSize(size)}
                        className={`px-4 py-2 rounded-lg border-2 transition-colors ${
                          selectedSize === size
                            ? 'border-blue-600 bg-blue-50 text-blue-600'
                            : 'border-gray-300 hover:border-gray-400'
                        }`}
                      >
                        {size}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {/* Quantity Selector */}
              <div>
                <h3 className="mb-2">Quantity</h3>
                <div className="flex items-center gap-3">
                  <button
                    onClick={() => setQuantity(Math.max(1, quantity - 1))}
                    className="p-2 border border-gray-300 rounded-lg hover:bg-gray-100"
                  >
                    <Minus className="w-4 h-4" />
                  </button>
                  <span className="w-12 text-center">{quantity}</span>
                  <button
                    onClick={() => setQuantity(Math.min(product.stockQuantity, quantity + 1))}
                    className="p-2 border border-gray-300 rounded-lg hover:bg-gray-100"
                    disabled={quantity >= product.stockQuantity}
                  >
                    <Plus className="w-4 h-4" />
                  </button>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex gap-3">
                <button
                  onClick={handleAddToCart}
                  disabled={!product.inStock}
                  className={`flex-1 py-3 rounded-lg transition-colors flex items-center justify-center gap-2 ${
                    product.inStock
                      ? 'bg-orange-500 text-white hover:bg-orange-600'
                      : 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  }`}
                >
                  <ShoppingCart className="w-5 h-5" />
                  Add to Cart
                </button>
                <button
                  onClick={handleBuyNow}
                  disabled={!product.inStock}
                  className={`flex-1 py-3 rounded-lg transition-colors flex items-center justify-center gap-2 ${
                    product.inStock
                      ? 'bg-blue-600 text-white hover:bg-blue-700'
                      : 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  }`}
                >
                  {`Buy Now - ${formatPrice(product.price * quantity)}`}
                </button>
                <button
                  onClick={() => onToggleFavorite(product)}
                  className={`p-3 rounded-lg border-2 transition-colors ${
                    isFavorite
                      ? 'border-red-500 bg-red-50'
                      : 'border-gray-300 hover:border-red-500'
                  }`}
                >
                  <Heart className={`w-6 h-6 ${isFavorite ? 'fill-red-500 text-red-500' : ''}`} />
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Feedback Section */}
        <FeedbackSection
          reviews={product.reviews}
          productName={product.name}
          productId={product.id}
          onSubmitReview={(rating, comment) => onSubmitReview(product.id, rating, comment)}
          isLoggedIn={isLoggedIn}
        />

        {/* Recommendations Section */}
        {isLoadingRecommendations ? (
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="mb-6">You May Also Like</h2>
            <div className="flex justify-center items-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              <span className="ml-3 text-gray-600">Loading recommendations...</span>
            </div>
          </div>
        ) : recommendations.length > 0 && (
          <RecommendationSection
            products={recommendations}
            title="You May Also Like"
            onProductClick={onProductClick}
            onAddToCart={onAddToCartQuick}
            viewedProducts={viewedProducts}
          />
        )}
      </div>
    </div>
  );
}
