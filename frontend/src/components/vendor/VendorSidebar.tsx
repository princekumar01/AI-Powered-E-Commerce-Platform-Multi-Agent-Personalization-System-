import { Package, Warehouse, Truck, RotateCcw, BarChart3, LogOut } from 'lucide-react';

interface VendorSidebarProps {
  currentPage: string;
  onNavigate: (page: string) => void;
  onLogout: () => void;
}

export function VendorSidebar({ currentPage, onNavigate, onLogout }: VendorSidebarProps) {
  const menuItems = [
    { id: 'fulfillment', name: 'Fulfillment Dashboard', icon: Package },
    { id: 'inventory', name: 'Inventory Management', icon: Warehouse },
    { id: 'shipping', name: 'Shipping Management', icon: Truck },
    { id: 'returns', name: 'Returns Management', icon: RotateCcw },
  ];

  return (
    <div className="w-64 bg-gray-900 text-white min-h-screen flex flex-col">
      {/* Logo */}
      <div className="p-6 border-b border-gray-800">
        <h2 className="text-white mb-1">ShopHub</h2>
        <p className="text-sm text-gray-400">Operations Portal</p>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-4">
        <div className="space-y-1">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = currentPage === item.id;
            return (
              <button
                key={item.id}
                onClick={() => onNavigate(item.id)}
                className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-gray-300 hover:bg-gray-800 hover:text-white'
                }`}
              >
                <Icon className="w-5 h-5" />
                <span>{item.name}</span>
              </button>
            );
          })}
        </div>
      </nav>

      {/* Logout */}
      <div className="p-4 border-t border-gray-800">
        <button
          onClick={onLogout}
          className="w-full flex items-center gap-3 px-4 py-3 text-gray-300 hover:bg-gray-800 hover:text-white rounded-lg transition-colors"
        >
          <LogOut className="w-5 h-5" />
          <span>Logout</span>
        </button>
      </div>
    </div>
  );
}
