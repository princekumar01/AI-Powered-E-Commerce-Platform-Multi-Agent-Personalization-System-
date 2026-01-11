import { ArrowLeft, Package, Truck, CheckCircle, Clock, MapPin, RotateCcw, X } from 'lucide-react';
import { useState, useEffect } from 'react';

interface OrderTrackingPageProps {
  onBack: () => void;
  userData?: any;
}

interface OrderDetails {
  order_id: string;
  customer_name: string;
  shipping_address: string;
  order_date: string;
  status: string;
  tracking_number: string;
  estimated_delivery: string;
  product_name: string;
  quantity: number;
  price: number;
  timeline: Array<{
    status: string;
    date: string;
    completed: boolean;
    description: string;
  }>;
}

export function OrderTrackingPage({ onBack, userData }: OrderTrackingPageProps) {
  const [orderDetails, setOrderDetails] = useState<OrderDetails | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [userOrders, setUserOrders] = useState<any[]>([]);
  const [selectedOrderId, setSelectedOrderId] = useState<string>('');
  const [showReturnModal, setShowReturnModal] = useState(false);
  const [returnReason, setReturnReason] = useState('');
  const [submittingReturn, setSubmittingReturn] = useState(false);

  // Fetch user orders on component mount
  useEffect(() => {
    if (userData?.id) {
      console.log('DEBUG OrderTracking: Fetching orders for user', userData.id);
      fetchUserOrders();
    }
  }, [userData?.id]);

  // Fetch order details when order ID changes
  useEffect(() => {
    if (selectedOrderId) {
      console.log('DEBUG OrderTracking: Fetching details for order', selectedOrderId);
      fetchOrderDetails(selectedOrderId);
    }
  }, [selectedOrderId]);

  const fetchUserOrders = async () => {
    try {
      console.log('DEBUG OrderTracking: Making API call to fetch orders for user', userData.id);
      const response = await fetch(`http://127.0.0.1:8000/api/orders/customer/${userData.id}`);
      const result = await response.json();
      
      console.log('DEBUG OrderTracking: API response:', result);
      
      if (result.success) {
        setUserOrders(result.orders);
        console.log('DEBUG OrderTracking: Set orders:', result.orders.length, 'orders');
        if (result.orders.length > 0 && !selectedOrderId) {
          setSelectedOrderId(result.orders[0].order_id);
          console.log('DEBUG OrderTracking: Auto-selected order:', result.orders[0].order_id);
        }
      } else {
        console.error('DEBUG OrderTracking: API returned error:', result.error);
      }
    } catch (error) {
      console.error('Error fetching user orders:', error);
    }
  };

  const fetchOrderDetails = async (orderIdToFetch: string) => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`http://127.0.0.1:8000/api/orders/track/${orderIdToFetch}`);
      const result = await response.json();
      
      if (result.success) {
        setOrderDetails(result.order);
      } else {
        setError(result.error || 'Order not found');
      }
    } catch (error) {
      setError('Failed to fetch order details');
      console.error('Error fetching order details:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status: string, completed: boolean) => {
    if (!completed) return <Clock className="w-5 h-5 text-gray-400" />;
    
    switch (status) {
      case 'Order Placed':
        return <CheckCircle className="w-5 h-5 text-green-600" />;
      case 'Processing':
        return <Package className="w-5 h-5 text-blue-600" />;
      case 'Shipped':
        return <Truck className="w-5 h-5 text-purple-600" />;
      case 'Delivered':
        return <MapPin className="w-5 h-5 text-green-600" />;
      default:
        return <CheckCircle className="w-5 h-5 text-green-600" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Order Placed':
        return 'text-green-600 bg-green-50';
      case 'Processing':
        return 'text-blue-600 bg-blue-50';
      case 'Shipped':
        return 'text-purple-600 bg-purple-50';
      case 'Delivered':
        return 'text-green-600 bg-green-50';
      case 'Cancelled':
        return 'text-red-600 bg-red-50';
      default:
        return 'text-gray-600 bg-gray-50';
    }
  };

  const canReturn = (orderDetails: OrderDetails) => {
    console.log('DEBUG canReturn: Order status is:', orderDetails.status);
    console.log('DEBUG canReturn: Order date is:', orderDetails.order_date);
    
    if (orderDetails.status.toLowerCase() !== 'delivered') {
      console.log('DEBUG canReturn: Status is not delivered, cannot return');
      return false;
    }
    
    const deliveryDate = new Date(orderDetails.order_date);
    const daysSinceDelivery = Math.floor((Date.now() - deliveryDate.getTime()) / (1000 * 60 * 60 * 24));
    console.log('DEBUG canReturn: Days since delivery:', daysSinceDelivery);
    
    const canReturnResult = daysSinceDelivery <= 7;
    console.log('DEBUG canReturn: Can return result:', canReturnResult);
    
    return canReturnResult;
  };

  const handleReturnRequest = async () => {
    if (!returnReason.trim()) {
      alert('Please provide a reason for return');
      return;
    }

    setSubmittingReturn(true);
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/orders/${selectedOrderId}/return-request`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason: returnReason })
      });
      
      const result = await response.json();
      if (result.success) {
        alert('Return request submitted successfully!');
        setShowReturnModal(false);
        setReturnReason('');
        fetchOrderDetails(selectedOrderId); // Refresh order details
      } else {
        alert('Failed to submit return request: ' + result.error);
      }
    } catch (error) {
      alert('Error submitting return request');
    } finally {
      setSubmittingReturn(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin w-12 h-12 border-4 border-blue-600 border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-gray-600">Loading order details...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b sticky top-0 z-20">
        <div className="max-w-7xl mx-auto px-4 py-3">
          <button
            onClick={onBack}
            className="flex items-center gap-2 text-gray-600 hover:text-blue-600 transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
            Back to Orders
          </button>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 py-8">
        <h1 className="text-2xl font-bold mb-6">Track Your Order</h1>

        {/* Order Selection */}
        {userOrders.length > 1 && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-6">
            <h2 className="text-lg font-semibold mb-4">Select Order to Track</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {userOrders.map((order) => (
                <button
                  key={order.order_id}
                  onClick={() => setSelectedOrderId(order.order_id)}
                  className={`p-4 rounded-lg border-2 text-left transition-all ${
                    selectedOrderId === order.order_id
                      ? 'border-blue-600 bg-blue-50'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <div className="flex justify-between items-start mb-2">
                    <span className="font-medium">{order.order_id}</span>
                    <span className={`px-2 py-1 rounded-full text-xs ${getStatusColor(order.status)}`}>
                      {order.status}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600">{order.product_name}</p>
                  <p className="text-sm text-gray-500">{new Date(order.order_date).toLocaleDateString()}</p>
                </button>
              ))}
            </div>
          </div>
        )}

        {error ? (
          <div className="bg-white rounded-lg shadow-md p-8 text-center">
            <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <Package className="w-8 h-8 text-red-600" />
            </div>
            <h2 className="text-xl font-semibold mb-2">Order Not Found</h2>
            <p className="text-gray-600 mb-4">{error}</p>
          </div>
        ) : orderDetails ? (
          <div className="space-y-6">
            {/* Order Info */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h2 className="text-xl font-semibold">Order {orderDetails.order_id}</h2>
                  <p className="text-gray-600">Placed on {new Date(orderDetails.order_date).toLocaleDateString()}</p>
                </div>
                <span className={`px-3 py-1 rounded-full text-sm ${getStatusColor(orderDetails.status)}`}>
                  {orderDetails.status}
                </span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h3 className="font-medium mb-2">Product Details</h3>
                  <p className="text-gray-600">{orderDetails.product_name}</p>
                  <p className="text-sm text-gray-500">Quantity: {orderDetails.quantity}</p>
                  <p className="text-sm text-gray-500">Price: ₹{orderDetails.price}</p>
                </div>
                <div>
                  <h3 className="font-medium mb-2">Delivery Address</h3>
                  <p className="text-gray-600 text-sm">{orderDetails.shipping_address}</p>
                  {orderDetails.tracking_number && (
                    <div className="mt-2">
                      <p className="text-sm font-medium">Tracking Number:</p>
                      <p className="text-sm text-blue-600 font-mono">{orderDetails.tracking_number}</p>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Order Timeline */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-semibold mb-6">Order Timeline</h3>
              <div className="space-y-4">
                {orderDetails.timeline.map((step, index) => (
                  <div key={index} className="flex items-start gap-4">
                    <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${
                      step.completed ? 'bg-green-100' : 'bg-gray-100'
                    }`}>
                      {getStatusIcon(step.status, step.completed)}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-1">
                        <h4 className={`font-medium ${step.completed ? 'text-gray-900' : 'text-gray-500'}`}>
                          {step.status}
                        </h4>
                        <span className="text-sm text-gray-500">
                          {new Date(step.date).toLocaleDateString()}
                        </span>
                      </div>
                      <p className={`text-sm ${step.completed ? 'text-gray-600' : 'text-gray-400'}`}>
                        {step.description}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Return Button */}
            {orderDetails && canReturn(orderDetails) && (
              <div className="bg-orange-50 border border-orange-200 rounded-lg p-4">
                <div className="flex items-center gap-3 mb-4">
                  <RotateCcw className="w-5 h-5 text-orange-600" />
                  <div>
                    <p className="font-medium text-orange-900">Return Available</p>
                    <p className="text-sm text-orange-700">You can return this item within 7 days of delivery</p>
                  </div>
                </div>
                <div 
                  onClick={() => setShowReturnModal(true)}
                  className="bg-red-600 text-white px-6 py-3 rounded-lg cursor-pointer hover:bg-red-700 transition-colors font-medium text-center"
                >
                  Return Item
                </div>
              </div>
            )}

            {/* Estimated Delivery */}
            {orderDetails.estimated_delivery && (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <div className="flex items-center gap-3">
                  <Truck className="w-5 h-5 text-blue-600" />
                  <div>
                    <p className="font-medium text-blue-900">Estimated Delivery</p>
                    <p className="text-sm text-blue-700">
                      {new Date(orderDetails.estimated_delivery).toLocaleDateString()}
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="bg-white rounded-lg shadow-md p-8 text-center">
            <Package className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <h2 className="text-xl font-semibold mb-2">No Orders Found</h2>
            <p className="text-gray-600">You haven't placed any orders yet.</p>
          </div>
        )}
      </div>

      {/* Return Modal */}
      {showReturnModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold">Return Request</h3>
              <button
                onClick={() => setShowReturnModal(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            
            <div className="mb-4">
              <p className="text-sm text-gray-600 mb-2">Order: {selectedOrderId}</p>
              <p className="text-sm text-gray-600 mb-4">Please provide a reason for returning this item:</p>
              
              <select
                value={returnReason}
                onChange={(e) => setReturnReason(e.target.value)}
                className="w-full p-3 border border-gray-300 rounded-lg mb-3"
              >
                <option value="">Select a reason...</option>
                <option value="Product defective - not working properly">Product defective - not working properly</option>
                <option value="Wrong item received - different from order">Wrong item received - different from order</option>
                <option value="Product damaged during shipping">Product damaged during shipping</option>
                <option value="Not as described - different specifications">Not as described - different specifications</option>
                <option value="Wrong size - too small">Wrong size - too small</option>
                <option value="Wrong size - too large">Wrong size - too large</option>
                <option value="Wrong color - different from order">Wrong color - different from order</option>
                <option value="Changed mind - no longer needed">Changed mind - no longer needed</option>
                <option value="Poor quality - not satisfied">Poor quality - not satisfied</option>
              </select>
              
              <textarea
                value={returnReason}
                onChange={(e) => setReturnReason(e.target.value)}
                placeholder="Or describe your reason here..."
                className="w-full p-3 border border-gray-300 rounded-lg h-20 resize-none"
              />
            </div>
            
            <div className="flex gap-3">
              <button
                onClick={() => setShowReturnModal(false)}
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                onClick={handleReturnRequest}
                disabled={submittingReturn || !returnReason.trim()}
                className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
              >
                {submittingReturn ? 'Submitting...' : 'Submit Return Request'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
