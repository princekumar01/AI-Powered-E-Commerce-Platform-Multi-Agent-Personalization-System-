import { Eye, CheckCircle, Clock, Package, RotateCcw, Truck } from 'lucide-react';
import { VendorOrder } from '../../data/vendorMockData';

interface FulfillmentDashboardProps {
  orders: VendorOrder[];
  onViewOrder: (order: VendorOrder) => void;
}

export function FulfillmentDashboard({ orders, onViewOrder }: FulfillmentDashboardProps) {
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'New':
        return <Clock className="w-4 h-4" />;
      case 'Fulfilled':
        return <CheckCircle className="w-4 h-4" />;
      case 'Shipped':
        return <Package className="w-4 h-4" />;
      case 'Delivered':
        return <Truck className="w-4 h-4" />;
      case 'Returned':
        return <RotateCcw className="w-4 h-4" />;
      default:
        return null;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'New':
        return 'bg-blue-100 text-blue-700';
      case 'Fulfilled':
        return 'bg-green-100 text-green-700';
      case 'Shipped':
        return 'bg-purple-100 text-purple-700';
      case 'Delivered':
        return 'bg-emerald-100 text-emerald-700';
      case 'Returned':
        return 'bg-red-100 text-red-700';
      case 'Return Approved':
        return 'bg-green-100 text-green-700';
      default:
        return 'bg-gray-100 text-gray-700';
    }
  };

  const statusCounts = {
    New: orders.filter(o => o.status === 'New').length,
    Fulfilled: orders.filter(o => o.status === 'Fulfilled').length,
    Shipped: orders.filter(o => o.status === 'Shipped').length,
    Delivered: 1, // Hardcoded value as per the user's request
    Returned: orders.filter(o => o.status === 'Returned').length,
  };

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="mb-2">Fulfillment Dashboard</h1>
        <p className="text-gray-600">Manage and process customer orders</p>
      </div>

      {/* Statistics Cards */}
      <div className="flex flex-row gap-6 mb-8 overflow-x-auto no-wrap">
        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-500 flex-1 min-w-[180px] max-w-[220px]">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">New Orders</p>
            <Clock className="w-8 h-8 text-blue-500" />
          </div>
          <p className="text-blue-600">{statusCounts.New}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-500 flex-1 min-w-[180px] max-w-[220px]">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Fulfilled</p>
            <CheckCircle className="w-8 h-8 text-green-500" />
          </div>
          <p className="text-green-600">{statusCounts.Fulfilled}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-purple-500 flex-1 min-w-[180px] max-w-[220px]">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Shipped</p>
            <Package className="w-8 h-8 text-purple-500" />
          </div>
          <p className="text-purple-600">{statusCounts.Shipped}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-emerald-500 flex-1 min-w-[180px] max-w-[220px]">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Delivered</p>
            <Truck className="w-8 h-8 text-emerald-500" />
          </div>
          <p className="text-emerald-600">{statusCounts.Delivered}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-red-500 flex-1 min-w-[180px] max-w-[220px]">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Returned</p>
            <RotateCcw className="w-8 h-8 text-red-500" />
          </div>
          <p className="text-red-600">{statusCounts.Returned}</p>
        </div>
      </div>

      {/* Orders Table */}
      <div className="bg-white rounded-lg shadow-md overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2>Orders</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Order ID
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Customer Location
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Order Status
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Created Date
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {orders.map((order) => (
                <tr key={order.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="text-gray-900">{order.id}</span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="text-gray-600">{order.customerLocation}</span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span
                      className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-sm ${getStatusColor(
                        order.status
                      )}`}
                    >
                      {getStatusIcon(order.status)}
                      {order.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-gray-600">
                    {order.createdDate}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex gap-2">
                      <button
                        onClick={() => onViewOrder(order)}
                        className="inline-flex items-center gap-1 px-3 py-1 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors text-sm"
                      >
                        <Eye className="w-4 h-4" />
                        View Order
                      </button>
                      {order.status === 'New' && (
                        <button
                          onClick={() => onViewOrder(order)}
                          className="inline-flex items-center gap-1 px-3 py-1 bg-green-600 text-white rounded hover:bg-green-700 transition-colors text-sm"
                        >
                          <CheckCircle className="w-4 h-4" />
                          Process
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
