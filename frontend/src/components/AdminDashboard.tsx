import { BarChart3, ShoppingCart, LogOut } from 'lucide-react';

interface AdminDashboardProps {
  onSelectOption: (option: 'feedback' | 'address-validation') => void;
  onLogout: () => void;
}

export function AdminDashboard({ onSelectOption, onLogout }: AdminDashboardProps) {
  const adminOptions = [
    {
      id: 'feedback' as const,
      title: 'Feedback Analysis',
      description: 'Analyze customer feedback and reviews',
      icon: BarChart3,
      color: 'blue',
    },
    {
      id: 'address-validation' as const,
      title: 'Address Validation',
      description: 'Validate customer addresses and delivery locations',
      icon: ShoppingCart,
      color: 'green',
    },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
            <p className="text-gray-600">Manage platform operations</p>
          </div>
          <button
            onClick={onLogout}
            className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-red-600 transition-colors"
          >
            <LogOut className="w-5 h-5" />
            Logout
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 py-12">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">Welcome, Admin</h2>
          <p className="text-gray-600 text-lg">Choose an option to get started</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {adminOptions.map((option) => {
            const Icon = option.icon;
            return (
              <button
                key={option.id}
                onClick={() => onSelectOption(option.id)}
                className={`p-8 rounded-2xl border-2 transition-all hover:shadow-xl transform hover:-translate-y-1 text-left ${
                  option.color === 'blue' 
                    ? 'border-blue-200 hover:border-blue-400 bg-white hover:bg-blue-50' 
                    : 'border-green-200 hover:border-green-400 bg-white hover:bg-green-50'
                }`}
              >
                <div className={`w-16 h-16 rounded-full mb-6 flex items-center justify-center ${
                  option.color === 'blue' ? 'bg-blue-100' : 'bg-green-100'
                }`}>
                  <Icon className={`w-8 h-8 ${
                    option.color === 'blue' ? 'text-blue-600' : 'text-green-600'
                  }`} />
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-3">{option.title}</h3>
                <p className="text-gray-600">{option.description}</p>
              </button>
            );
          })}
        </div>
      </main>
    </div>
  );
}
