import { Package, Truck, CheckCircle } from 'lucide-react';
import { Shipment } from '../../data/vendorMockData';

interface ShippingManagementPageProps {
  shipments: Shipment[];
}

export function ShippingManagementPage({ shipments }: ShippingManagementPageProps) {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Packed':
        return 'bg-blue-100 text-blue-700';
      case 'Shipped':
        return 'bg-purple-100 text-purple-700';
      case 'Delivered':
        return 'bg-green-100 text-green-700';
      default:
        return 'bg-gray-100 text-gray-700';
    }
  };

  const statusCounts = {
    Packed: shipments.filter(s => s.status === 'Packed').length,
    Shipped: shipments.filter(s => s.status === 'Shipped').length,
    Delivered: shipments.filter(s => s.status === 'Delivered').length,
  };

  const renderStatusProgress = (status: 'Packed' | 'Shipped' | 'Delivered') => {
    const steps = ['Packed', 'Shipped', 'Delivered'];
    const currentIndex = steps.indexOf(status);

    return (
      <div className="flex items-center gap-2">
        {steps.map((step, index) => {
          const isCompleted = index <= currentIndex;
          const isCurrent = index === currentIndex;

          return (
            <div key={step} className="flex items-center">
              {/* Step Circle */}
              <div className="flex flex-col items-center">
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center transition-colors ${
                    isCompleted
                      ? isCurrent
                        ? 'bg-blue-600'
                        : 'bg-green-600'
                      : 'bg-gray-300'
                  }`}
                >
                  {isCompleted ? (
                    step === 'Packed' ? (
                      <Package className="w-4 h-4 text-white" />
                    ) : step === 'Shipped' ? (
                      <Truck className="w-4 h-4 text-white" />
                    ) : (
                      <CheckCircle className="w-4 h-4 text-white" />
                    )
                  ) : (
                    <div className="w-2 h-2 bg-white rounded-full"></div>
                  )}
                </div>
                <span
                  className={`text-xs mt-1 ${
                    isCompleted ? 'text-gray-900' : 'text-gray-500'
                  }`}
                >
                  {step}
                </span>
              </div>

              {/* Connector Line */}
              {index < steps.length - 1 && (
                <div
                  className={`w-12 h-1 mx-2 ${
                    index < currentIndex ? 'bg-green-600' : 'bg-gray-300'
                  }`}
                ></div>
              )}
            </div>
          );
        })}
      </div>
    );
  };

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="mb-2">Shipping Management</h1>
        <p className="text-gray-600">Track and manage shipment status</p>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-500">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Packed</p>
            <Package className="w-8 h-8 text-blue-500" />
          </div>
          <p className="text-blue-600">{statusCounts.Packed}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-purple-500">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Shipped</p>
            <Truck className="w-8 h-8 text-purple-500" />
          </div>
          <p className="text-purple-600">{statusCounts.Shipped}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-500">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Delivered</p>
            <CheckCircle className="w-8 h-8 text-green-500" />
          </div>
          <p className="text-green-600">{statusCounts.Delivered}</p>
        </div>
      </div>

      {/* Shipments Table */}
      <div className="bg-white rounded-lg shadow-md overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2>Active Shipments</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Shipment ID
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Order ID
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Warehouse
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Created Date
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Est. Delivery
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Progress
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {shipments.map((shipment) => (
                <tr key={shipment.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="font-medium text-gray-900">{shipment.id}</span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-gray-600">
                    {shipment.orderId}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-gray-600">
                    {shipment.warehouse}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-gray-600">
                    {shipment.createdDate}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-gray-600">
                    {shipment.estimatedDelivery}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span
                      className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-sm ${getStatusColor(
                        shipment.status
                      )}`}
                    >
                      {shipment.status === 'Packed' && <Package className="w-4 h-4" />}
                      {shipment.status === 'Shipped' && <Truck className="w-4 h-4" />}
                      {shipment.status === 'Delivered' && (
                        <CheckCircle className="w-4 h-4" />
                      )}
                      {shipment.status}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    {renderStatusProgress(shipment.status)}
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
