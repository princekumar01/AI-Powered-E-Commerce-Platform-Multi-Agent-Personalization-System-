import { ArrowLeft, Package, Clock, CheckCircle, Truck } from 'lucide-react';
import { useState, useEffect } from 'react';

interface OrderHistoryPageProps {
  onBack: () => void;
  onTrackOrder: (orderId: string) => void;
  userData?: any;
}

interface DatabaseOrder {
  order_id: string;
  shipping_address: string;
  order_date: string;
  status: string;
  tracking_number: string;
  estimated_delivery: string;
  product_name: string;
  quantity: number;
  price: number;
}

export function OrderHistoryPage({ onBack, onTrackOrder, userData }: OrderHistoryPageProps) {
  const [orders, setOrders] = useState<DatabaseOrder[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (userData?.id) {
      fetchOrders();
    }
  }, [userData?.id]);

  const fetchOrders = async () => {
    try {
      setLoading(true);
      const response = await fetch(`http://127.0.0.1:8000/api/orders/customer/${userData.id}`);
      const result = await response.json();
      
      if (result.success) {
        setOrders(result.orders);
      }
    } catch (error) {
      console.error('Error fetching orders:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'Delivered':
        return <CheckCircle className="w-5 h-5 text-green-600" />;
      case 'Shipped':
        return <Truck className="w-5 h-5 text-blue-600" />;
      case 'Processing':
      case 'Order Placed':
        return <Package className="w-5 h-5 text-yellow-600" />;
      default:
        return <Clock className="w-5 h-5 text-gray-600" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Delivered':
        return 'bg-green-100 text-green-700';
      case 'Shipped':
        return 'bg-blue-100 text-blue-700';
      case 'Processing':
      case 'Order Placed':
        return 'bg-yellow-100 text-yellow-700';
      default:
        return 'bg-gray-100 text-gray-700';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin w-12 h-12 border-4 border-blue-600 border-t-transparent rounded-full mx-auto mb-4"></div>
          <p className="text-gray-600">Loading your orders...</p>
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
            Back to Home
          </button>
        </div>
      </div>

      <div className="max-w-5xl mx-auto px-4 py-8">
        <h1 className="mb-6">Order History</h1>

        {orders.length === 0 ? (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <Package className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500 mb-4">No orders yet</p>
            <button
              onClick={onBack}
              className="text-blue-600 hover:underline"
            >
              Start Shopping
            </button>
          </div>
        ) : (
          <div className="space-y-4">
            {orders.map((order) => (
              <div key={order.id} className="bg-white rounded-lg shadow-md p-6">
                {/* Order Header */}
                <div className="flex justify-between items-start mb-4 pb-4 border-b">
                  <div>
                    <div className="flex items-center gap-3 mb-2">
                      <h3>{order.order_id}</h3>
                      <span className={`px-3 py-1 rounded-full text-sm ${getStatusColor(order.status)}`}>
                        {getStatusIcon(order.status)}
                        <span className="ml-1">{order.status}</span>
                      </span>
                    </div>
                    <p className="text-sm text-gray-600">Placed on {new Date(order.order_date).toLocaleDateString()}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-gray-600 text-sm mb-1">Total Amount</p>
                    <p className="text-blue-600">₹{order.price.toFixed(2)}</p>
                  </div>
                </div>

                {/* Order Items */}
                <div className="space-y-3 mb-4">
                  <div className="flex gap-4">
                    <div className="w-20 h-20 bg-gray-200 rounded flex items-center justify-center">
                      <Package className="w-8 h-8 text-gray-400" />
                    </div>
                    <div className="flex-1">
                      <p className="mb-1">{order.product_name}</p>
                      <p className="text-sm text-gray-600">Quantity: {order.quantity}</p>
                      {order.tracking_number && (
                        <p className="text-sm text-gray-600">Tracking: {order.tracking_number}</p>
                      )}
                    </div>
                    <div className="text-right">
                      <p>₹{order.price.toFixed(2)}</p>
                    </div>
                  </div>
                </div>

                {/* Action Buttons */}
                <div className="flex gap-3 pt-4 border-t">
                  <button
                    onClick={() => onTrackOrder(order.order_id)}
                    className="flex-1 py-2 border-2 border-blue-600 text-blue-600 rounded-lg hover:bg-blue-50 transition-colors"
                  >
                    Track Order
                  </button>
                  <button className="flex-1 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors">
                    Download Invoice
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
