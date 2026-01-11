import { AlertTriangle, Package, TrendingDown } from 'lucide-react';
import { useState } from 'react';
import { InventoryItem } from '../../data/vendorMockData';

interface InventoryManagementPageProps {
  warehouses: string[];
  inventoryData: Record<string, InventoryItem[]>;
}

export function InventoryManagementPage({
  warehouses,
  inventoryData,
}: InventoryManagementPageProps) {
  const [selectedWarehouse, setSelectedWarehouse] = useState(warehouses[0]);

  const inventory = inventoryData[selectedWarehouse] || [];

  const lowStockItems = inventory.filter(
    (item) => item.availableQuantity < item.lowStockThreshold
  );

  const totalItems = inventory.reduce(
    (sum, item) => sum + item.availableQuantity + item.reservedQuantity,
    0
  );

  const totalAvailable = inventory.reduce((sum, item) => sum + item.availableQuantity, 0);
  const totalReserved = inventory.reduce((sum, item) => sum + item.reservedQuantity, 0);

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="mb-2">Inventory Management</h1>
        <p className="text-gray-600">Monitor and manage warehouse inventory levels</p>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-500">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Total Items</p>
            <Package className="w-8 h-8 text-blue-500" />
          </div>
          <p className="text-blue-600">{totalItems}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-500">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Available</p>
            <Package className="w-8 h-8 text-green-500" />
          </div>
          <p className="text-green-600">{totalAvailable}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-yellow-500">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Reserved</p>
            <Package className="w-8 h-8 text-yellow-500" />
          </div>
          <p className="text-yellow-600">{totalReserved}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-red-500">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Low Stock</p>
            <AlertTriangle className="w-8 h-8 text-red-500" />
          </div>
          <p className="text-red-600">{lowStockItems.length}</p>
        </div>
      </div>

      {/* Warehouse Selector and Inventory Table */}
      <div className="bg-white rounded-lg shadow-md overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <h2>Warehouse Inventory</h2>
          <div className="flex items-center gap-3">
            <label className="text-sm text-gray-600">Warehouse:</label>
            <select
              value={selectedWarehouse}
              onChange={(e) => setSelectedWarehouse(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {warehouses.map((warehouse) => (
                <option key={warehouse} value={warehouse}>
                  {warehouse}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Low Stock Alert */}
        {lowStockItems.length > 0 && (
          <div className="px-6 py-3 bg-red-50 border-b border-red-100">
            <div className="flex items-center gap-2 text-red-700">
              <AlertTriangle className="w-5 h-5" />
              <span className="text-sm">
                {lowStockItems.length} item(s) below low stock threshold
              </span>
            </div>
          </div>
        )}

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  SKU
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Product Name
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Available Quantity
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Reserved Quantity
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Total
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Status
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {inventory.map((item) => {
                const isLowStock = item.availableQuantity < item.lowStockThreshold;
                const total = item.availableQuantity + item.reservedQuantity;

                return (
                  <tr
                    key={item.sku}
                    className={`${
                      isLowStock ? 'bg-red-50' : 'hover:bg-gray-50'
                    } transition-colors`}
                  >
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="font-medium text-gray-900">{item.sku}</span>
                    </td>
                    <td className="px-6 py-4">
                      <span className="text-gray-900">{item.productName}</span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center gap-2">
                        <span
                          className={
                            isLowStock ? 'text-red-600' : 'text-green-600'
                          }
                        >
                          {item.availableQuantity}
                        </span>
                        {isLowStock && (
                          <TrendingDown className="w-4 h-4 text-red-600" />
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-yellow-600">
                      {item.reservedQuantity}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-900">
                      {total}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {isLowStock ? (
                        <span className="inline-flex items-center gap-1 px-3 py-1 bg-red-100 text-red-700 rounded-full text-sm">
                          <AlertTriangle className="w-4 h-4" />
                          Low Stock
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm">
                          In Stock
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {/* Legend */}
        <div className="px-6 py-4 bg-gray-50 border-t border-gray-200">
          <div className="flex items-center gap-6 text-sm text-gray-600">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-green-500 rounded"></div>
              <span>Available: Ready to fulfill</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-yellow-500 rounded"></div>
              <span>Reserved: Allocated to orders</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-red-500 rounded"></div>
              <span>Low Stock: Below threshold</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
