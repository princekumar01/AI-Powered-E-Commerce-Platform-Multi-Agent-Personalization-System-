import { ArrowLeft, Heart } from 'lucide-react';
import { Product } from '../types/product';
import { ProductCard } from './ProductCard';

interface FavoritesPageProps {
  onBack: () => void;
  favorites: Product[];
  onProductClick: (product: Product) => void;
  onAddToCart: (product: Product) => void;
  onRemoveFavorite: (product: Product) => void;
}

export function FavoritesPage({
  onBack,
  favorites,
  onProductClick,
  onAddToCart,
  onRemoveFavorite,
}: FavoritesPageProps) {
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
            Back to Shopping
          </button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="flex items-center gap-3 mb-6">
          <Heart className="w-8 h-8 text-red-500 fill-red-500" />
          <h1>My Favorites ({favorites.length})</h1>
        </div>

        {favorites.length === 0 ? (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <Heart className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500 mb-4">You haven't added any favorites yet</p>
            <button
              onClick={onBack}
              className="text-blue-600 hover:underline"
            >
              Start Shopping
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {favorites.map((product) => (
              <div key={product.id} className="relative">
                <ProductCard
                  product={product}
                  onProductClick={onProductClick}
                  onAddToCart={onAddToCart}
                />
                <button
                  onClick={() => onRemoveFavorite(product)}
                  className="absolute top-2 right-2 p-2 bg-white rounded-full shadow-md hover:bg-red-50 transition-colors z-10"
                >
                  <Heart className="w-5 h-5 fill-red-500 text-red-500" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
