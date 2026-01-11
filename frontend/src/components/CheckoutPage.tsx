import { ArrowLeft, CreditCard, Wallet, Building, CheckCircle } from 'lucide-react';
import { useState, useEffect } from 'react';
import { Product } from '../types/product';
import { getPaymentDiscounts } from '../services/api';

interface CheckoutPageProps {
  onBack: () => void;
  product: Product;
  quantity: number;
  selectedColor?: string;
  selectedSize?: string;
  onPlaceOrder: (paymentMethod: string) => void;
  userData?: any;
}

type PaymentMethod = 'card' | 'upi' | 'netbanking' | 'cod';

export function CheckoutPage({
  onBack,
  product,
  quantity,
  selectedColor,
  selectedSize,
  onPlaceOrder,
  userData,
}: CheckoutPageProps) {
  const [selectedPayment, setSelectedPayment] = useState<PaymentMethod | null>(null);
  const [showSuccess, setShowSuccess] = useState(false);
  const [paymentDiscount, setPaymentDiscount] = useState<any>(null);
  const [selectedAddress, setSelectedAddress] = useState<any>(null);
  const [showAddressModal, setShowAddressModal] = useState(false);

  // Set default address on component mount
  useEffect(() => {
    if (userData?.addresses?.length > 0) {
      // Use the first address as a string
      setSelectedAddress({
        fullAddress: userData.addresses[0],
        type: "Home"
      });
    } else {
      // Fallback address if user has no addresses
      setSelectedAddress({
        fullAddress: "123 Main Street, Default City, Default State 12345",
        type: "Home"
      });
    }
  }, [userData]);

  const subtotal = product.price * quantity;
  const shipping = subtotal > 50 ? 0 : 10;
  
  // Calculate discount based on selected payment method and discount agent response
  const discountAmount = paymentDiscount?.discount_total || 0;
  
  const total = subtotal + shipping - discountAmount;

  // Fetch payment discounts when component mounts or payment method changes
  useEffect(() => {
    const fetchDiscounts = async () => {
      if (!userData?.id || !selectedPayment) return;
      
      console.log('Fetching discounts for:', { userId: userData.id, paymentMethod: selectedPayment });
      const cartItems = [{ sku: product.id, quantity }];
      const discounts = await getPaymentDiscounts(cartItems, selectedPayment, userData.id);
      console.log('Discount response:', discounts);
      setPaymentDiscount(discounts);
    };
    fetchDiscounts();
  }, [product.id, quantity, selectedPayment, userData?.id]);

  const handlePlaceOrder = async () => {
    if (!selectedPayment) {
      alert('Please select a payment method');
      return;
    }

    if (!selectedAddress) {
      alert('Please select a delivery address');
      return;
    }

    try {
      setShowSuccess(true);
      
      // Create order in database
      const orderData = {
        user_id: userData?.id,
        shipping_address: selectedAddress?.fullAddress || "Address not available",
        cart_items: [{
          sku: product.id.toString(),
          quantity: quantity
        }],
        payment_method: selectedPayment
      };

      console.log('DEBUG: Order data being sent:', orderData);

      const response = await fetch('http://127.0.0.1:8000/api/orders/create', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(orderData)
      });

      const result = await response.json();
      
      if (result.success) {
        console.log('Order created successfully:', result.order_ids);
        setTimeout(() => {
          onPlaceOrder(selectedPayment);
        }, 2000);
      } else {
        console.error('Order creation failed:', result.error);
        alert('Failed to create order. Please try again.');
        setShowSuccess(false);
      }
    } catch (error) {
      console.error('Error creating order:', error);
      alert('Failed to create order. Please try again.');
      setShowSuccess(false);
    }
  };

  const paymentMethods = [
    {
      id: 'card' as PaymentMethod,
      name: 'Credit/Debit Card',
      icon: CreditCard,
      description: 'Visa, Mastercard, Amex',
    },
    {
      id: 'upi' as PaymentMethod,
      name: 'UPI',
      icon: Wallet,
      description: 'Google Pay, PhonePe, Paytm',
    },
    {
      id: 'netbanking' as PaymentMethod,
      name: 'Net Banking',
      icon: Building,
      description: 'All major banks',
    },
    {
      id: 'cod' as PaymentMethod,
      name: 'Cash on Delivery',
      icon: CheckCircle,
      description: 'Pay when you receive',
    },
  ];

  if (showSuccess) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="bg-white rounded-lg shadow-xl p-8 max-w-md w-full text-center">
          <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <CheckCircle className="w-12 h-12 text-green-600" />
          </div>
          <h2 className="mb-2">Order Placed Successfully!</h2>
          <p className="text-gray-600 mb-4">
            Your order has been confirmed and will be delivered soon.
          </p>
          <div className="animate-spin w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full mx-auto"></div>
        </div>
      </div>
    );
  }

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
            Back to Product
          </button>
        </div>
      </div>

      <div className="max-w-5xl mx-auto px-4 py-8">
        <h1 className="mb-8">Complete Your Purchase</h1>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Payment Methods */}
          <div className="lg:col-span-2 space-y-4">
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="mb-4">Select Payment Method</h2>
              <div className="space-y-3">
                {paymentMethods.map((method) => {
                  const Icon = method.icon;
                  return (
                    <button
                      key={method.id}
                      onClick={() => setSelectedPayment(method.id)}
                      className={`w-full p-4 rounded-lg border-2 transition-all flex items-center gap-4 ${
                        selectedPayment === method.id
                          ? 'border-blue-600 bg-blue-50'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <div
                        className={`w-12 h-12 rounded-full flex items-center justify-center ${
                          selectedPayment === method.id
                            ? 'bg-blue-100'
                            : 'bg-gray-100'
                        }`}
                      >
                        <Icon
                          className={`w-6 h-6 ${
                            selectedPayment === method.id
                              ? 'text-blue-600'
                              : 'text-gray-600'
                          }`}
                        />
                      </div>
                      <div className="flex-1 text-left">
                        <p className="mb-1">{method.name}</p>
                        <p className="text-sm text-gray-500">{method.description}</p>
                      </div>
                      <div
                        className={`w-5 h-5 rounded-full border-2 flex items-center justify-center ${
                          selectedPayment === method.id
                            ? 'border-blue-600'
                            : 'border-gray-300'
                        }`}
                      >
                        {selectedPayment === method.id && (
                          <div className="w-3 h-3 bg-blue-600 rounded-full"></div>
                        )}
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Delivery Address */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="mb-4">Delivery Address</h2>
              {selectedAddress ? (
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="mb-1">{userData?.name || 'Customer'}</p>
                  <p className="text-gray-600 text-sm">{selectedAddress.fullAddress}</p>
                  <p className="text-gray-600 text-sm">{userData?.phone || 'Phone not provided'}</p>
                </div>
              ) : (
                <div className="p-4 bg-yellow-50 rounded-lg border border-yellow-200">
                  <p className="text-yellow-800">No address selected</p>
                </div>
              )}
              <button 
                onClick={() => setShowAddressModal(true)}
                className="mt-3 text-blue-600 hover:underline text-sm"
              >
                {selectedAddress ? 'Change Address' : 'Select Address'}
              </button>
            </div>
          </div>

          {/* Order Summary */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-md p-6 sticky top-20">
              <h2 className="mb-4">Order Summary</h2>

              {/* Product Info */}
              <div className="mb-4 pb-4 border-b">
                <div className="flex gap-3 mb-3">
                  <img
                    src={product.image}
                    alt={product.name}
                    className="w-16 h-16 object-cover rounded"
                  />
                  <div className="flex-1">
                    <p className="text-sm mb-1">{product.name}</p>
                    <p className="text-sm text-gray-500">Qty: {quantity}</p>
                    {selectedColor && (
                      <p className="text-sm text-gray-500">Color: {selectedColor}</p>
                    )}
                    {selectedSize && (
                      <p className="text-sm text-gray-500">Size: {selectedSize}</p>
                    )}
                  </div>
                </div>
              </div>

              {/* Price Details */}
              <div className="space-y-3 mb-6">
                <div className="flex justify-between">
                  <span className="text-gray-600">Subtotal</span>
                  <span>₹{subtotal.toFixed(2)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Shipping</span>
                  <span>{shipping === 0 ? 'Free' : `₹${shipping.toFixed(2)}`}</span>
                </div>
                {discountAmount > 0 && (
                  <div className="flex justify-between text-green-600">
                    <span>Discount ({selectedPayment})</span>
                    <span>-₹{discountAmount.toFixed(2)}</span>
                  </div>
                )}
                {paymentDiscount?.applied_discounts && paymentDiscount.applied_discounts.length > 0 && (
                  <div className="text-sm text-green-600">
                    {paymentDiscount.applied_discounts.map((discount: any, index: number) => (
                      <p key={index} className="text-xs">
                        • {discount.name || 'Discount'}: ₹{discount.amount || 0}
                      </p>
                    ))}
                  </div>
                )}
                <div className="border-t pt-3 flex justify-between">
                  <span>Total</span>
                  <span>₹{total.toFixed(2)}</span>
                </div>
              </div>

              {/* Place Order Button */}
              <button
                onClick={handlePlaceOrder}
                disabled={!selectedPayment || !selectedAddress}
                className={`w-full py-3 rounded-lg transition-colors ${
                  selectedPayment && selectedAddress
                    ? 'bg-blue-600 text-white hover:bg-blue-700'
                    : 'bg-gray-300 text-gray-500 cursor-not-allowed'
                }`}
              >
                Place Order
              </button>

              {/* Security Badge */}
              <div className="mt-4 pt-4 border-t">
                <p className="text-sm text-gray-600 text-center">
                  🔒 Secure Payment
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Address Selection Modal */}
        {showAddressModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
              <h3 className="text-lg font-semibold mb-4">Select Delivery Address</h3>
              
              <div className="space-y-3 max-h-60 overflow-y-auto">
                {userData?.addresses?.map((address: string, index: number) => (
                  <button
                    key={index}
                    onClick={() => {
                      setSelectedAddress({ fullAddress: address, type: "Home" });
                      setShowAddressModal(false);
                    }}
                    className={`w-full p-3 text-left border rounded-lg transition-colors ${
                      selectedAddress?.fullAddress === address
                        ? 'border-blue-600 bg-blue-50'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                  >
                    <p className="text-sm text-gray-600">{address}</p>
                  </button>
                ))}
              </div>
              
              {(!userData?.addresses || userData.addresses.length === 0) && (
                <p className="text-gray-500 text-center py-4">
                  No addresses found. Please add an address in your profile.
                </p>
              )}
              
              <div className="flex gap-3 mt-4">
                <button
                  onClick={() => setShowAddressModal(false)}
                  className="flex-1 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
