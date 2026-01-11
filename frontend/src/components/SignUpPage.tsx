import { User, Building, ShoppingBag, ArrowLeft, Shield } from 'lucide-react';
import { useState } from 'react';

interface SignUpPageProps {
  onSignUp: (userData: any) => void;
  onBack: () => void;
}

export function SignUpPage({ onSignUp, onBack }: SignUpPageProps) {
  const [selectedUserType, setSelectedUserType] = useState<'customer' | 'admin' | 'vendor' | 'security' | null>(null);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const userTypes = [
    {
      type: 'customer' as const,
      title: 'Customer',
      description: 'Shop and track your orders',
      icon: ShoppingBag,
      color: 'blue',
    },
    {
      type: 'admin' as const,
      title: 'Admin',
      description: 'Manage platform operations',
      icon: User,
      color: 'purple',
    },
    {
      type: 'vendor' as const,
      title: 'Store Manager',
      description: 'Sell your products',
      icon: Building,
      color: 'green',
    },
    {
      type: 'security' as const,
      title: 'Security Management',
      description: 'Monitor security and compliance',
      icon: Shield,
      color: 'red',
    },
  ];

  // Map frontend role names to database role names
  const roleMapping = {
    'customer': 'customer',
    'admin': 'admin',
    'vendor': 'store_manager',  // vendor in frontend = store_manager in DB
    'security': 'security_manager'  // security in frontend = security_manager in DB
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedUserType || !name || !email || !password || !confirmPassword) {
      setError('All fields are required');
      return;
    }
    
    if (password !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }
    
    setIsLoading(true);
    setError('');
    
    try {
      const response = await fetch('http://127.0.0.1:8000/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          name, 
          email, 
          password, 
          role: roleMapping[selectedUserType] // Map frontend role to database role
        })
      });
      
      const data = await response.json();
      
      if (response.ok && data.success) {
        onSignUp(data.user);
      } else {
        setError(data.detail || 'Registration failed. Please try again.');
      }
    } catch (error: any) {
      console.error('Registration error:', error);
      setError('Network error. Please check your connection and try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Back to Home */}
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-gray-600 hover:text-blue-600 mb-6 transition-colors"
        >
          <ArrowLeft className="w-5 h-5" />
          Back to Home
        </button>

        <div className="bg-white rounded-2xl shadow-xl p-8">
          {/* Logo and Title */}
          <div className="text-center mb-8">
            <h1 className="text-blue-600 mb-2">ShopHub</h1>
            <p className="text-gray-600">Create a new account</p>
          </div>

          {!selectedUserType ? (
            /* User Type Selection */
            <div className="space-y-4">
              <p className="text-center text-gray-700 mb-6">Select your account type</p>
              {userTypes.map((userType) => {
                const Icon = userType.icon;
                return (
                  <button
                    key={userType.type}
                    onClick={() => setSelectedUserType(userType.type)}
                    className={`w-full p-5 rounded-xl border-2 transition-all hover:shadow-lg flex items-center gap-4 ${
                      userType.color === 'blue' ? 'border-blue-200 hover:border-blue-400' :
                      userType.color === 'purple' ? 'border-purple-200 hover:border-purple-400' :
                      userType.color === 'green' ? 'border-green-200 hover:border-green-400' :
                      'border-red-200 hover:border-red-400'
                    }`}
                  >
                    <div className={`w-14 h-14 rounded-full flex items-center justify-center ${
                      userType.color === 'blue' ? 'bg-blue-100' :
                      userType.color === 'purple' ? 'bg-purple-100' :
                      userType.color === 'green' ? 'bg-green-100' :
                      'bg-red-100'
                    }`}>
                      <Icon className={`w-7 h-7 ${
                        userType.color === 'blue' ? 'text-blue-600' :
                        userType.color === 'purple' ? 'text-purple-600' :
                        userType.color === 'green' ? 'text-green-600' :
                        'text-red-600'
                      }`} />
                    </div>
                    <div className="flex-1 text-left">
                      <p className="mb-1 font-medium">{userType.title}</p>
                      <p className="text-sm text-gray-500">{userType.description}</p>
                    </div>
                  </button>
                );
              })}
            </div>
          ) : (
            /* Sign Up Form */
            <form onSubmit={handleSubmit} className="space-y-5">
              <button
                type="button"
                onClick={() => setSelectedUserType(null)}
                className="text-sm text-gray-600 hover:text-blue-600 mb-4"
              >
                ← Change account type
              </button>

              <div className="text-center mb-6">
                <p className="text-gray-700">
                  Sign up as <span className="font-medium capitalize">{selectedUserType}</span>
                </p>
              </div>

              <div>
                <label htmlFor="name" className="block text-sm mb-2 text-gray-700">
                  Full Name
                </label>
                <input
                  type="text"
                  id="name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                  placeholder="Your full name"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label htmlFor="email" className="block text-sm mb-2 text-gray-700">
                  Email Address
                </label>
                <input
                  type="email"
                  id="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  placeholder="your.email@example.com"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label htmlFor="password" className="block text-sm mb-2 text-gray-700">
                  Password
                </label>
                <input
                  type="password"
                  id="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  placeholder="Create a strong password"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label htmlFor="confirmPassword" className="block text-sm mb-2 text-gray-700">
                  Confirm Password
                </label>
                <input
                  type="password"
                  id="confirmPassword"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  required
                  placeholder="Confirm your password"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              {error && (
                <div className="bg-red-50 border border-red-200 rounded-lg p-3 text-red-700 text-sm">
                  {error}
                </div>
              )}

              <button
                type="submit"
                disabled={isLoading}
                className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
              >
                {isLoading ? 'Creating Account...' : 'Create Account'}
              </button>

              <p className="text-center text-sm text-gray-600">
                Already have an account?{' '}
                <a href="#" className="text-blue-600 hover:underline">
                  Sign In
                </a>
              </p>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}
