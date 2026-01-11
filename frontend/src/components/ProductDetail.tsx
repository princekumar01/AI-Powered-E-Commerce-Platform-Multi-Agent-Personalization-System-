import { X } from 'lucide-react';
import { Star, ShoppingCart } from 'lucide-react';
import { Product } from '../types/product';

interface ProductDetailProps {
  product: Product;
  onClose: () => void;
}

export function ProductDetail({ product, onClose }: ProductDetailProps) {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        <div className="sticky top-0 bg-white border-b px-6 py-4 flex items-center justify-between">
          <h2>Product Details</h2>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
            aria-label="Close"
          >
            <X className="w-6 h-6" />
          </button>
        </div>
        
        <div className="p-6">
          <div className="aspect-[16/9] overflow-hidden rounded-lg bg-gray-100 mb-6 relative">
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
          
          <div className="space-y-4">
            <div>
              <p className="text-gray-500 mb-1">{product.category}</p>
              <h2 className="mb-2">{product.name}</h2>
              
              <div className="flex items-center gap-2 mb-3">
                <div className="flex items-center gap-1">
                  <Star className="w-5 h-5 fill-yellow-400 text-yellow-400" />
                  <span>{product.rating}</span>
                </div>
                <span className="text-gray-500">({product.reviews.length} reviews)</span>
              </div>
              
              <div className="flex items-center gap-3">
                <p className="text-blue-600">₹{product.price.toFixed(2)}</p>
                {product.originalPrice && (
                  <p className="text-gray-400 line-through">
                    ₹{product.originalPrice.toFixed(2)}
                  </p>
                )}
                {product.discount && (
                  <span className="text-green-600">Save ₹{(product.originalPrice! - product.price).toFixed(2)}</span>
                )}
              </div>
            </div>
            
            <div>
              <h3 className="mb-2">Description</h3>
              <p className="text-gray-600">{product.description}</p>
            </div>
            
            <div>
              <h3 className="mb-2">Features</h3>
              <ul className="list-disc list-inside space-y-1">
                {product.features.map((feature, index) => (
                  <li key={index} className="text-gray-600">{feature}</li>
                ))}
              </ul>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-gray-500 text-sm mb-1">Brand</p>
                <p>{product.brand}</p>
              </div>
              <div>
                <p className="text-gray-500 text-sm mb-1">Stock</p>
                <p className={product.inStock ? 'text-green-600' : 'text-red-600'}>
                  {product.inStock ? 'In Stock' : 'Out of Stock'}
                </p>
              </div>
            </div>
            
            <button className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition-colors flex items-center justify-center gap-2">
              <ShoppingCart className="w-5 h-5" />
              Add to Cart
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
