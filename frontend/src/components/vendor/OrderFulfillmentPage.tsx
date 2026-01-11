import { ArrowLeft, MapPin, Package, CheckCircle, XCircle, Sparkles } from 'lucide-react';
import { VendorOrder, Warehouse } from '../../data/vendorMockData';
import { useState, useEffect } from 'react';
import { storeManagerApi } from '../../services/storeManagerApi';

interface OrderFulfillmentPageProps {
  order: VendorOrder;
  warehouses: Warehouse[];
  onBack: () => void;
  onFulfillOrder: (orderId: string, warehouseId: string) => void;
  onRejectOrder: (orderId: string) => void;
}

export function OrderFulfillmentPage({
  order,
  warehouses,
  onBack,
  onFulfillOrder,
  onRejectOrder,
}: OrderFulfillmentPageProps) {
  const [recommendation, setRecommendation] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [fulfillmentDetails, setFulfillmentDetails] = useState<any>(null);
  const [shippingDetails, setShippingDetails] = useState<any>(null);
  const [returnDetails, setReturnDetails] = useState<any>(null);

  useEffect(() => {
    const fetchOrderDetails = async () => {
      if (order.status === 'New') {
        // Fetch warehouse recommendation for new orders
        try {
          const response = await storeManagerApi.getWarehouseRecommendation(order, order.customerLocation);
          console.log('Received recommendation response:', response);
          setRecommendation(response?.recommendation);
        } catch (error) {
          console.error('Failed to get recommendation:', error);
          const fallbackRec = getFallbackRecommendation(order.customerLocation);
          setRecommendation(fallbackRec);
        }
      } else if (order.status === 'Fulfilled') {
        // Fetch fulfillment details for fulfilled orders
        try {
          const details = await storeManagerApi.getFulfillmentDetails(order.id.replace('ORD-', ''));
          setFulfillmentDetails(details);
        } catch (error) {
          console.error('Failed to get fulfillment details:', error);
        }
      } else if (order.status === 'Shipped') {
        // Fetch shipping details for shipped orders
        try {
          const details = await storeManagerApi.getShippingDetails(order.id.replace('ORD-', ''));
          setShippingDetails(details);
        } catch (error) {
          console.error('Failed to get shipping details:', error);
        }
      } else if (order.status === 'return_approved' || order.status === 'return_rejected') {
        // Fetch return details for returned orders
        try {
          const details = await storeManagerApi.getReturnDetails(order.id.replace('ORD-', ''));
          setReturnDetails(details);
        } catch (error) {
          console.error('Failed to get return details:', error);
        }
      } else if (order.status === 'Returned') {
        // Fetch return details for pending return requests
        try {
          const details = await storeManagerApi.getReturnDetails(order.id.replace('ORD-', ''));
          setReturnDetails(details);
        } catch (error) {
          console.error('Failed to get return details:', error);
        }
      }
      setLoading(false);
    };
    
    fetchOrderDetails();
  }, [order]);

  const getFallbackRecommendation = (customerLocation: string) => {
    const location = customerLocation.toLowerCase();
    
    if (location.includes('india') || location.includes('gujarat') || location.includes('ahmedabad')) {
      return {
        recommended_warehouse_id: '10',
        reasoning: `Warehouse 10 in Mumbai, India is the nearest warehouse to your location in India. Domestic delivery ensures faster shipping and no international delays.`,
        estimated_delivery_days: 2,
        confidence_score: 0.9
      };
    } else if (location.includes('new york') || location.includes('ny')) {
      return {
        recommended_warehouse_id: '1',
        reasoning: `Warehouse 1 in Newark, NJ is the closest warehouse to New York, providing optimal East Coast delivery with minimal shipping time.`,
        estimated_delivery_days: 1,
        confidence_score: 0.95
      };
    } else if (location.includes('california') || location.includes('los angeles')) {
      return {
        recommended_warehouse_id: '2',
        reasoning: `Warehouse 2 in Los Angeles, CA offers local delivery for California customers, ensuring same-day or next-day delivery options.`,
        estimated_delivery_days: 1,
        confidence_score: 0.95
      };
    } else if (location.includes('texas') || location.includes('dallas')) {
      return {
        recommended_warehouse_id: '3',
        reasoning: `Warehouse 3 in Dallas, TX is strategically located for Central US delivery, providing efficient shipping to Texas and surrounding states.`,
        estimated_delivery_days: 2,
        confidence_score: 0.9
      };
    } else {
      return {
        recommended_warehouse_id: '1',
        reasoning: `Warehouse 1 in Newark, NJ selected as the primary fulfillment center with nationwide shipping capabilities and reliable delivery network.`,
        estimated_delivery_days: 3,
        confidence_score: 0.8
      };
    }
  };
  const getWarehouseName = (warehouseId: string) => {
    const warehouseNames: Record<string, string> = {
      '1': 'Newark, NJ',
      '2': 'Los Angeles, CA', 
      '3': 'Dallas, TX',
      '4': 'Atlanta, GA',
      '7': 'Hyderabad, IN',
      '8': 'Kolkata, IN',
      '9': 'Delhi, IN',
      '10': 'Mumbai, IN'
    };
    return warehouseNames[warehouseId] || 'Unknown Location';
  };

  const checkInventoryAvailability = (warehouse: Warehouse) => {
    for (const item of order.items) {
      const available = warehouse.inventory[item.sku] || 0;
      if (available < item.quantity) {
        return false;
      }
    }
    return true;
  };

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-6">
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-gray-600 hover:text-blue-600 mb-4 transition-colors"
        >
          <ArrowLeft className="w-5 h-5" />
          Back to Dashboard
        </button>
        
        <h1 className="mb-2">Order Fulfillment Details</h1>
        <p className="text-gray-600">Process and assign warehouse for order fulfillment</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Order Information */}
        <div className="lg:col-span-1 space-y-6">
          {/* Order Details Card */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="mb-4">Order Information</h2>
            <div className="space-y-3">
              <div>
                <p className="text-sm text-gray-600 mb-1">Order ID</p>
                <p>{order.id}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600 mb-1">Created Date</p>
                <p>{order.createdDate}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600 mb-1">Status</p>
                <span className="inline-block px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm">
                  {order.status}
                </span>
              </div>
            </div>
          </div>

          {/* Order Items Card */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="mb-4">Order Items</h3>
            <div className="space-y-3">
              {order.items.map((item, index) => (
                <div key={index} className="pb-3 border-b last:border-0">
                  <div className="flex items-start justify-between mb-1">
                    <p className="text-sm">{item.name}</p>
                    <span className="text-sm text-gray-600">x{item.quantity}</span>
                  </div>
                  <p className="text-xs text-gray-500">SKU: {item.sku}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Delivery Location Card */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center gap-2 mb-4">
              <MapPin className="w-5 h-5 text-gray-600" />
              <h3>Delivery Location</h3>
            </div>
            <div className="text-sm text-gray-600 space-y-1">
              <p>{order.deliveryLocation.address}</p>
              <p>
                {order.deliveryLocation.city}, {order.deliveryLocation.state}{' '}
                {order.deliveryLocation.zip}
              </p>
            </div>
          </div>
        </div>

        {/* Warehouse Selection */}
        <div className="lg:col-span-2">
          <div className="bg-white rounded-lg shadow-md p-6">
            {order.status === 'New' && (
              <>
                <div className="mb-6">
                  <h2 className="mb-2">AI Warehouse Recommendation</h2>
                  <p className="text-sm text-gray-600">
                    Optimal warehouse selected based on location and inventory
                  </p>
                </div>

                {/* AI Recommendation Card */}
                {loading ? (
                  <div className="bg-gray-50 border border-gray-200 rounded-lg p-6">
                    <div className="text-center text-gray-500">Loading AI recommendation...</div>
                  </div>
                ) : recommendation ? (
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
                    <div className="flex items-center gap-3 mb-4">
                      <Sparkles className="w-6 h-6 text-blue-600" />
                      <h3 className="text-lg font-semibold text-blue-900">Recommended Warehouse</h3>
                    </div>
                    
                    <div className="space-y-3">
                      <div>
                        <p className="text-sm text-gray-600">Warehouse ID & Location</p>
                        <p className="text-lg font-medium text-gray-900">
                          Warehouse {recommendation.recommended_warehouse_id} - {getWarehouseName(recommendation.recommended_warehouse_id)}
                        </p>
                      </div>
                      
                      <div>
                        <p className="text-sm text-gray-600">AI Reasoning</p>
                        <p className="text-gray-800">
                          {recommendation.reasoning}
                        </p>
                      </div>
                      
                      <div className="flex items-center gap-4 pt-3">
                        <div>
                          <p className="text-sm text-gray-600">Estimated Delivery</p>
                          <p className="font-medium text-green-600">{recommendation.estimated_delivery_days} days</p>
                        </div>
                        <div>
                          <p className="text-sm text-gray-600">Confidence</p>
                          <p className="font-medium text-green-600">{Math.round(recommendation.confidence_score * 100)}%</p>
                        </div>
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="bg-red-50 border border-red-200 rounded-lg p-6">
                    <div className="text-center text-red-600">Unable to get warehouse recommendation</div>
                  </div>
                )}

                {/* Action Buttons */}
                <div className="mt-6 pt-6 border-t flex gap-3">
                  <button
                    onClick={async () => {
                      const success = await storeManagerApi.fulfillOrder(
                        order.id.replace('ORD-', ''),
                        recommendation?.recommended_warehouse_id || "1",
                        recommendation?.reasoning || "Warehouse assigned"
                      );
                      if (success) {
                        alert('Order fulfilled successfully!');
                        onBack();
                      }
                    }}
                    disabled={!recommendation}
                    className="px-6 py-2 bg-green-600 text-white rounded hover:bg-green-700 transition-colors flex items-center gap-2 disabled:bg-gray-400"
                  >
                    <CheckCircle className="w-4 h-4" />
                    Fulfill Order with Recommended Warehouse
                  </button>
                  
                  <button
                    onClick={async () => {
                      const success = await storeManagerApi.rejectOrder(
                        order.id.replace('ORD-', ''),
                        "Insufficient inventory or other issues"
                      );
                      if (success) {
                        alert('Order rejected successfully!');
                        onBack();
                      }
                    }}
                    className="px-6 py-2 border-2 border-red-600 text-red-600 rounded hover:bg-red-50 transition-colors flex items-center gap-2"
                  >
                    <XCircle className="w-4 h-4" />
                    Reject Order
                  </button>
                </div>
              </>
            )}

            {order.status === 'Fulfilled' && (
              <>
                <div className="mb-6">
                  <h2 className="mb-2">Order Fulfilled</h2>
                  <p className="text-sm text-gray-600">
                    Order has been fulfilled and is ready for shipping
                  </p>
                </div>

                <div className="bg-green-50 border border-green-200 rounded-lg p-6">
                  <div className="flex items-center gap-3 mb-4">
                    <CheckCircle className="w-6 h-6 text-green-600" />
                    <h3 className="text-lg font-semibold text-green-900">Order Successfully Fulfilled</h3>
                  </div>
                  
                  <p className="text-gray-700 mb-6">
                    This order has been processed and is ready to be shipped to the customer.
                  </p>
                  
                  <button
                    onClick={async () => {
                      const success = await storeManagerApi.shipOrder(order.id.replace('ORD-', ''));
                      if (success) {
                        alert('Order shipped successfully!');
                        onBack();
                      }
                    }}
                    className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors flex items-center gap-2"
                  >
                    <Package className="w-4 h-4" />
                    Ship Item
                  </button>
                </div>
              </>
            )}

            {order.status === 'Shipped' && (
              <>
                <div className="mb-6">
                  <h2 className="mb-2">Shipping Details</h2>
                  <p className="text-sm text-gray-600">
                    Order has been shipped and is in transit
                  </p>
                </div>

                {loading ? (
                  <div className="bg-gray-50 border border-gray-200 rounded-lg p-6">
                    <div className="text-center text-gray-500">Loading shipping details...</div>
                  </div>
                ) : shippingDetails ? (
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
                    <div className="flex items-center gap-3 mb-4">
                      <Package className="w-6 h-6 text-blue-600" />
                      <h3 className="text-lg font-semibold text-blue-900">Package Shipped</h3>
                    </div>
                    
                    <div className="space-y-3">
                      <div>
                        <p className="text-sm text-gray-600">Tracking Number</p>
                        <p className="text-lg font-medium text-gray-900 font-mono">{shippingDetails.tracking_number}</p>
                      </div>
                      
                      <div>
                        <p className="text-sm text-gray-600">Carrier</p>
                        <p className="text-gray-800">{shippingDetails.carrier}</p>
                      </div>
                      
                      <div className="flex items-center gap-4">
                        <div>
                          <p className="text-sm text-gray-600">Shipping Cost</p>
                          <p className="font-medium text-gray-900">${shippingDetails.shipping_cost}</p>
                        </div>
                        <div>
                          <p className="text-sm text-gray-600">Status</p>
                          <p className="font-medium text-blue-600">{shippingDetails.status}</p>
                        </div>
                      </div>
                      
                      <div>
                        <p className="text-sm text-gray-600">Estimated Delivery</p>
                        <p className="text-gray-800">{shippingDetails.estimated_delivery}</p>
                      </div>
                    </div>
                    
                    <div className="mt-6 pt-4 border-t">
                      <button
                        onClick={async () => {
                          const success = await storeManagerApi.deliverOrder(order.id.replace('ORD-', ''));
                          if (success) {
                            alert('Order marked as delivered successfully!');
                            onBack();
                          }
                        }}
                        className="px-6 py-2 bg-green-600 text-white rounded hover:bg-green-700 transition-colors flex items-center gap-2"
                      >
                        <CheckCircle className="w-4 h-4" />
                        Deliver Item
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
                    <div className="text-center text-yellow-600">Shipping details not available</div>
                  </div>
                )}
              </>
            )}

            {(order.status === 'return_approved' || order.status === 'return_rejected' || order.status === 'Returned') && (
              <>
                <div className="mb-6">
                  <h2 className="mb-2">Return Details</h2>
                  <p className="text-sm text-gray-600">
                    {order.status === 'Returned' ? 'Customer return request awaiting review' : 'Customer return request and administrative response'}
                  </p>
                </div>

                {loading ? (
                  <div className="bg-gray-50 border border-gray-200 rounded-lg p-6">
                    <div className="text-center text-gray-500">Loading return details...</div>
                  </div>
                ) : returnDetails ? (
                  <div className={`border rounded-lg p-6 ${
                    returnDetails.return_status === 'approved' 
                      ? 'bg-green-50 border-green-200' 
                      : returnDetails.return_status === 'rejected'
                      ? 'bg-red-50 border-red-200'
                      : 'bg-yellow-50 border-yellow-200'
                  }`}>
                    <div className="flex items-center gap-3 mb-4">
                      {returnDetails.return_status === 'approved' ? (
                        <CheckCircle className="w-6 h-6 text-green-600" />
                      ) : returnDetails.return_status === 'rejected' ? (
                        <XCircle className="w-6 h-6 text-red-600" />
                      ) : (
                        <Package className="w-6 h-6 text-yellow-600" />
                      )}
                      <h3 className={`text-lg font-semibold ${
                        returnDetails.return_status === 'approved' ? 'text-green-900' 
                        : returnDetails.return_status === 'rejected' ? 'text-red-900'
                        : 'text-yellow-900'
                      }`}>
                        {returnDetails.status_message}
                      </h3>
                    </div>
                    
                    <div className="space-y-4">
                      <div>
                        <p className="text-sm text-gray-600 font-medium">Customer's Return Reason:</p>
                        <p className="text-gray-800 bg-white p-3 rounded border mt-1">
                          {returnDetails.customer_reason}
                        </p>
                      </div>
                      
                      {returnDetails.admin_response && (
                        <div>
                          <p className="text-sm text-gray-600 font-medium">Administrative Response:</p>
                          <p className={`p-3 rounded border mt-1 ${
                            returnDetails.return_status === 'approved' 
                              ? 'text-green-800 bg-green-100 border-green-200' 
                              : 'text-red-800 bg-red-100 border-red-200'
                          }`}>
                            {returnDetails.admin_response}
                          </p>
                        </div>
                      )}
                      
                      <div className="flex items-center gap-4 pt-3 border-t">
                        <div>
                          <p className="text-sm text-gray-600">Return Date</p>
                          <p className="font-medium text-gray-900">{new Date(returnDetails.return_date).toLocaleDateString()}</p>
                        </div>
                        {returnDetails.return_status === 'approved' && (
                          <div>
                            <p className="text-sm text-gray-600">Refund Amount</p>
                            <p className="font-medium text-green-600">${returnDetails.refund_amount}</p>
                          </div>
                        )}
                      </div>
                      
                      {returnDetails.show_buttons && (
                        <div className="flex gap-3 pt-4 border-t">
                          <button
                            onClick={async () => {
                              const success = await storeManagerApi.finalApproveReturn(order.id.replace('ORD-', ''));
                              if (success) {
                                alert('Return finally approved!');
                                onBack();
                              }
                            }}
                            className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 transition-colors flex items-center gap-2"
                          >
                            <CheckCircle className="w-4 h-4" />
                            Approve
                          </button>
                          
                          <button
                            onClick={async () => {
                              const success = await storeManagerApi.finalRejectReturn(order.id.replace('ORD-', ''));
                              if (success) {
                                alert('Return finally rejected!');
                                onBack();
                              }
                            }}
                            className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors flex items-center gap-2"
                          >
                            <XCircle className="w-4 h-4" />
                            Reject
                          </button>
                        </div>
                      )}
                      {order.status === 'Returned' && !returnDetails?.show_buttons && (
                        <div className="flex gap-3 pt-4 border-t">
                          <button
                            onClick={async () => {
                              const success = await storeManagerApi.finalApproveReturn(order.id.replace('ORD-', ''));
                              if (success) {
                                alert('Return approved!');
                                onBack();
                              }
                            }}
                            className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 transition-colors flex items-center gap-2"
                          >
                            <CheckCircle className="w-4 h-4" />
                            Approve
                          </button>
                          
                          <button
                            onClick={async () => {
                              const success = await storeManagerApi.finalRejectReturn(order.id.replace('ORD-', ''));
                              if (success) {
                                alert('Return rejected!');
                                onBack();
                              }
                            }}
                            className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors flex items-center gap-2"
                          >
                            <XCircle className="w-4 h-4" />
                            Reject
                          </button>
                        </div>
                      )}
                    </div>
                  </div>
                ) : (
                  <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
                    <div className="text-center text-yellow-600">Return details not available</div>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
