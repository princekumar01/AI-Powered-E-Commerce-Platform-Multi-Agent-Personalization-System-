import { Search, ShoppingCart, User, Heart } from 'lucide-react';
import { useState, useRef, useEffect } from 'react';

interface HeaderProps {
  searchQuery: string;
  onSearchChange: (query: string) => void;
  onSearchSubmit: () => void;
  cartCount: number;
  onCartClick: () => void;
  onUserClick: () => void;
  userDropdownOpen: boolean;
  onUserDropdownClose: () => void;
  onProfileOptionClick: (option: string) => void;
  favoritesCount: number;
  onFavoritesClick: () => void;
  isLoggedIn: boolean;
  onSignInClick: () => void;
  userName?: string;
}

export function Header({
  searchQuery,
  onSearchChange,
  onSearchSubmit,
  cartCount,
  onCartClick,
  onUserClick,
  userDropdownOpen,
  onUserDropdownClose,
  onProfileOptionClick,
  favoritesCount,
  onFavoritesClick,
  isLoggedIn,
  onSignInClick,
  userName = 'User',
}: HeaderProps) {
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        onUserDropdownClose();
      }
    }

    if (userDropdownOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [userDropdownOpen, onUserDropdownClose]);

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      onSearchSubmit();
    }
  };

  return (
    <header className="bg-white shadow-md sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 py-4">
        <div className="flex items-center gap-4">
          {/* Logo */}
          <h1 className="text-blue-600 cursor-pointer whitespace-nowrap">ShopHub</h1>

          {/* Search Bar */}
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 w-5 h-5" />
            <input
              type="text"
              placeholder="Search for products, brands, and more..."
              value={searchQuery}
              onChange={(e) => onSearchChange(e.target.value)}
              onKeyPress={handleKeyPress}
              className="w-full pl-10 pr-4 py-2.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {/* Favorites Icon */}
          <button
            onClick={onFavoritesClick}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors relative"
          >
            <Heart className="w-6 h-6" />
            {favoritesCount > 0 && (
              <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                {favoritesCount}
              </span>
            )}
          </button>

          {/* Cart Icon */}
          <button
            onClick={onCartClick}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors relative"
          >
            <ShoppingCart className="w-6 h-6" />
            {cartCount > 0 && (
              <span className="absolute -top-1 -right-1 bg-blue-600 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                {cartCount}
              </span>
            )}
          </button>

          {/* User Icon with Dropdown or Sign In */}
          <div className="relative" ref={dropdownRef}>
            {isLoggedIn ? (
              <>
                <button
                  onClick={onUserClick}
                  className="p-2 hover:bg-gray-100 rounded-full transition-colors"
                >
                  <User className="w-6 h-6" />
                </button>

                {/* User Dropdown */}
                {userDropdownOpen && (
                  <div className="absolute right-0 mt-2 w-56 bg-white rounded-lg shadow-xl border border-gray-200 py-2">
                    <div className="px-4 py-2 border-b border-gray-200">
                      <p className="text-sm text-gray-500">Welcome,</p>
                      <p>{userName}</p>
                    </div>
                    <button
                      onClick={() => onProfileOptionClick('profile')}
                      className="w-full px-4 py-2 text-left hover:bg-gray-100 transition-colors"
                    >
                      Personal Details
                    </button>
                    <button
                      onClick={() => onProfileOptionClick('orders')}
                      className="w-full px-4 py-2 text-left hover:bg-gray-100 transition-colors"
                    >
                      Order History
                    </button>
                    <button
                      onClick={() => onProfileOptionClick('track-order')}
                      className="w-full px-4 py-2 text-left hover:bg-gray-100 transition-colors"
                    >
                      Track Order
                    </button>
                    <button
                      onClick={() => onProfileOptionClick('wishlist')}
                      className="w-full px-4 py-2 text-left hover:bg-gray-100 transition-colors"
                    >
                      Wishlist
                    </button>
                    <button
                      onClick={() => onProfileOptionClick('addresses')}
                      className="w-full px-4 py-2 text-left hover:bg-gray-100 transition-colors"
                    >
                      Saved Addresses
                    </button>
                    <div className="border-t border-gray-200 my-2"></div>
                    <button
                      onClick={() => onProfileOptionClick('logout')}
                      className="w-full px-4 py-2 text-left hover:bg-gray-100 transition-colors text-red-600"
                    >
                      Logout
                    </button>
                  </div>
                )}
              </>
            ) : (
              <button
                onClick={onSignInClick}
                className="px-4 py-2 text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
              >
                Sign In
              </button>
            )}
          </div>
        </div>
      </div>
    </header>
  );
}
