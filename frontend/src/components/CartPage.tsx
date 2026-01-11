import { ArrowLeft, Plus, Minus, Trash2 } from 'lucide-react';
import { CartItem, Product } from '../types/product';
import { RecommendationSection } from './RecommendationSection';

interface CartPageProps {
  onBack: () => void;
  cartItems: CartItem[];
  onUpdateQuantity: (productId: number, newQuantity: number) => void;
  onRemoveItem: (productId: number) => void;
  onCheckout: () => void;
  recommendations: Product[];
  onProductClick: (product: Product) => void;
  onAddToCart: (product: Product) => void;
  viewedProducts?: Set<string>;
}

export function CartPage({
  onBack,
  cartItems,
  onUpdateQuantity,
  onRemoveItem,
  onCheckout,
  recommendations,
  onProductClick,
  onAddToCart,
  viewedProducts = new Set(),
}: CartPageProps) {
  const subtotal = cartItems.reduce(
    (sum, item) => sum + item.product.price * item.quantity,
    0
  );
  const shipping = subtotal > 50 ? 0 : 10;
  const total = subtotal + shipping;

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
            Continue Shopping
          </button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-8">
        <h1 className="mb-6">Shopping Cart ({cartItems.length} items)</h1>

        {cartItems.length === 0 ? (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <p className="text-gray-500 mb-4">Your cart is empty</p>
            <button
              onClick={onBack}
              className="text-blue-600 hover:underline"
            >
              Start Shopping
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Cart Items */}
            <div className="lg:col-span-2 space-y-4">
              {cartItems.map((item) => (
                <div key={item.product.id} className="bg-white rounded-lg shadow-md p-6">
                  <div className="flex gap-4">
                    {/* Product Image */}
                    <img
                      src={item.product.image}
                      alt={item.product.name}
                      className="w-32 h-32 object-cover rounded"
                    />

                    {/* Product Info */}
                    <div className="flex-1">
                      <div className="flex justify-between mb-2">
                        <div>
                          <h3 className="mb-1">{item.product.name}</h3>
                          <p className="text-sm text-gray-500 mb-1">{item.product.brand}</p>
                          {item.selectedColor && (
                            <p className="text-sm text-gray-600">Color: {item.selectedColor}</p>
                          )}
                          {item.selectedSize && (
                            <p className="text-sm text-gray-600">Size: {item.selectedSize}</p>
                          )}
                        </div>
                        <button
                          onClick={() => onRemoveItem(item.product.id)}
                          className="p-2 hover:bg-red-50 rounded-full transition-colors h-fit"
                        >
                          <Trash2 className="w-5 h-5 text-red-600" />
                        </button>
                      </div>

                      <p className="text-blue-600 mb-3">₹{item.product.price.toFixed(2)}</p>

                      {/* Stock Warning */}
                      {!item.product.inStock && (
                        <p className="text-red-600 text-sm mb-3">Out of Stock</p>
                      )}

                      {/* Quantity Controls */}
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          <button
                            onClick={() => onUpdateQuantity(item.product.id, item.quantity - 1)}
                            disabled={item.quantity <= 1}
                            className="p-1 border border-gray-300 rounded hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
                          >
                            <Minus className="w-4 h-4" />
                          </button>
                          <span className="w-12 text-center">{item.quantity}</span>
                          <button
                            onClick={() => onUpdateQuantity(item.product.id, item.quantity + 1)}
                            disabled={item.quantity >= item.product.stockQuantity}
                            className="p-1 border border-gray-300 rounded hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
                          >
                            <Plus className="w-4 h-4" />
                          </button>
                        </div>
                        <p className="text-xl">
                          ₹{(item.product.price * item.quantity).toFixed(2)}
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* Order Summary */}
            <div className="lg:col-span-1">
              <div className="bg-white rounded-lg shadow-md p-6 sticky top-20">
                <h2 className="mb-4">Order Summary</h2>

                <div className="space-y-3 mb-6">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Subtotal</span>
                    <span>₹{subtotal.toFixed(2)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Shipping</span>
                    <span>{shipping === 0 ? 'Free' : `₹${shipping.toFixed(2)}`}</span>
                  </div>
                  {subtotal < 50 && shipping > 0 && (
                    <p className="text-sm text-gray-500">
                      Add ₹{(50 - subtotal).toFixed(2)} more for free shipping!
                    </p>
                  )}
                  <div className="border-t pt-3 flex justify-between">
                    <span>Total</span>
                    <span>₹{total.toFixed(2)}</span>
                  </div>
                </div>

                <button
                  onClick={onCheckout}
                  className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition-colors mb-3"
                >
                  Proceed to Checkout
                </button>

                <button
                  onClick={onBack}
                  className="w-full border border-gray-300 py-3 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  Continue Shopping
                </button>

                {/* Security Badge */}
                <div className="mt-6 pt-6 border-t">
                  <p className="text-sm text-gray-600 text-center">
                    🔒 Secure Checkout
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Cart Recommendations */}
      {cartItems.length > 0 && recommendations.length > 0 && (
        <div className="max-w-7xl mx-auto px-4 pb-8">
          <RecommendationSection
            products={recommendations}
            title="Recommended for You"
            onProductClick={onProductClick}
            onAddToCart={onAddToCart}
            layout="horizontal"
            viewedProducts={viewedProducts}
          />
        </div>
      )}
    </div>
  );
}
