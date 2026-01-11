import { useState, useEffect, useMemo } from 'react';
import { Header } from './components/Header';
import { CategoryNav } from './components/CategoryNav';
import { ProductCard } from './components/ProductCard';
import { ProductDetailPage } from './components/ProductDetailPage';
import { CartPage } from './components/CartPage';
import { FavoritesPage } from './components/FavoritesPage';
import { CheckoutPage } from './components/CheckoutPage';
import { OrderTrackingPage } from './components/OrderTrackingPage';
import { OrderHistoryPage } from './components/OrderHistoryPage';
import { SignInPage } from './components/SignInPage';
import { SignUpPage } from './components/SignUpPage';
import { VendorDashboard } from './components/VendorDashboard';
import FeedbackAnalysisPage from './components/FeedbackAnalysisPage';
import { AdminDashboard } from './components/AdminDashboard';
import { AddressValidation } from './components/AddressValidation';
import { SecurityManagement } from './components/SecurityManagement';
import { AddressModal } from './components/AddressModal';
import { UserProfile } from './components/UserProfile';
import { Product, CartItem } from './types/product';
import { searchProducts, getAllProducts, getProductsByCategory, getRecommendations, getProductReviews, submitProductReview, getDiscountedProducts, getPaymentDiscounts, testBackend, addToCart, updateCartQuantity, removeFromCart, addToWishlist, removeFromWishlist, getWishlist, checkWishlistStatus, getCart, Product as BackendProduct } from './services/api';
import { getProductImage } from './utils/productImages';

// Import the transform function
function transformProduct(bp: BackendProduct): Product {
  const isInStock = (bp.stock_quantity || 0) > 0 && bp.status === 'available';
  
  let frontendCategory = bp.category;
  if (bp.category && bp.category.toLowerCase() === 'apparel') {
    frontendCategory = 'Clothing';
  }
  
  return {
    id: parseInt(bp.sku), // Convert string to number
    name: bp.name,
    category: frontendCategory,
    price: bp.price,
    description: bp.description || '',
    image: getProductImage(bp),
    brand: bp.brand || '',
    inStock: isInStock,
    rating: 4.0 + Math.random(),
    reviews: [],
    features: bp.tags || [],
    stockQuantity: bp.stock_quantity || 0
  };
}

const categories = ['For You', 'Electronics', 'Best Offers', 'Home & Kitchen', 'Sports', 'Clothing'];

// Simulate user interests for "For You" section
const userInterests = ['Electronics', 'Sports'];

type Page = 'home' | 'product-detail' | 'cart' | 'favorites' | 'checkout' | 'order-tracking' | 'order-history' | 'sign-in' | 'sign-up' | 'admin' | 'admin-feedback' | 'admin-address-validation' | 'security' | 'profile';

interface CheckoutData {
  product: Product;
  quantity: number;
  selectedColor?: string;
  selectedSize?: string;
}

interface UserData {
  id: number;
  email: string;
  name: string;
  role: string;
  phone?: string;
  addresses?: any[];
}

export default function App() {
  const [currentPage, setCurrentPage] = useState<Page>('home');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('For You');
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null);
  const [cartItems, setCartItems] = useState<CartItem[]>([]);
  const [favorites, setFavorites] = useState<Product[]>([]);
  const [isUserDropdownOpen, setIsUserDropdownOpen] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);
  const [checkoutData, setCheckoutData] = useState<CheckoutData | null>(null);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userData, setUserData] = useState<UserData | null>(null);
  const [productData, setProductData] = useState<Product[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [isLoadingCategory, setIsLoadingCategory] = useState(false);
  const [recommendations, setRecommendations] = useState<Product[]>([]);
  const [viewedProducts, setViewedProducts] = useState<Set<string>>(new Set());
  const [isLoadingRecommendations, setIsLoadingRecommendations] = useState(false);
  const [showAddressModal, setShowAddressModal] = useState(false);

  // Load wishlist and cart when user logs in
  useEffect(() => {
    const loadUserData = async () => {
      if (isLoggedIn && userData) {
        console.log('DEBUG App.tsx: Loading user data for user', userData.id);
        
        // Load wishlist
        const wishlistItems = await getWishlist(userData.id);
        console.log('DEBUG App.tsx: Wishlist items received:', wishlistItems);
        setFavorites(wishlistItems);
        
        // Load cart
        const cartItems = await getCart(userData.id);
        console.log('DEBUG App.tsx: Cart items received from API:', cartItems);
        console.log('DEBUG App.tsx: Cart items type:', typeof cartItems, 'length:', cartItems?.length);
        
        if (!cartItems || cartItems.length === 0) {
          console.log('DEBUG App.tsx: No cart items found or empty array');
          setCartItems([]);
          return;
        }
        
        // Transform cart items to match frontend format
        const transformedItems: CartItem[] = [];
        const seenProducts = new Set<string>();
        
        for (const item of cartItems) {
          try {
            console.log('DEBUG App.tsx: Processing cart item:', item.product_id, 'quantity:', item.quantity);
            
            // Check for duplicates
            if (seenProducts.has(item.product_id)) {
              console.warn('DEBUG App.tsx: Duplicate product detected:', item.product_id);
              continue;
            }
            seenProducts.add(item.product_id);
            
            const productResponse = await fetch(`http://127.0.0.1:8000/api/products/details`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ sku: item.product_id, user_id: userData.id })
            });
            
            if (productResponse.ok) {
              const productData = await productResponse.json();
              if (productData.success && productData.product) {
                const product = transformProduct(productData.product);
                transformedItems.push({
                  product,
                  quantity: item.quantity,
                  selectedColor: item.selected_color,
                  selectedSize: item.selected_size
                });
                console.log('DEBUG App.tsx: Added product to cart:', product.name, 'quantity:', item.quantity);
              }
            }
          } catch (error) {
            console.error('Failed to load product details for cart item:', error);
          }
        }
        
        console.log('DEBUG App.tsx: Final transformed cart items:', transformedItems.length, 'items');
        setCartItems(transformedItems);
      }
    };
    loadUserData();
  }, [isLoggedIn, userData]);

  // Load reviews when product is selected
  useEffect(() => {
    const loadReviews = async () => {
      if (selectedProduct) {
        const reviews = await getProductReviews(selectedProduct.id);
        setProductData(prev => 
          prev.map(p => 
            p.id === selectedProduct.id 
              ? { ...p, reviews }
              : p
          )
        );
        setSelectedProduct(prev => prev ? { ...prev, reviews } : null);
      }
    };
    loadReviews();
  }, [selectedProduct?.id]);

  // Load recommendations when cart page is accessed
  useEffect(() => {
    const loadCartRecommendations = async () => {
      if (currentPage === 'cart' && isLoggedIn && userData && cartItems.length > 0 && recommendations.length === 0) {
        const recs = await getRecommendations(userData.id);
        setRecommendations(recs);
      }
    };
    loadCartRecommendations();
  }, [currentPage, isLoggedIn, userData, cartItems.length, recommendations.length]);

  // Load recommendations when product is selected and user is logged in
  useEffect(() => {
    const loadRecommendations = async () => {
      if (selectedProduct && isLoggedIn && userData) {
        setIsLoadingRecommendations(true);
        const recs = await getRecommendations(userData.id);
        setRecommendations(recs.slice(0, 6));
        setIsLoadingRecommendations(false);
      }
    };
    loadRecommendations();
  }, [selectedProduct, isLoggedIn, userData]);

  // Validate user session and role on page load
  useEffect(() => {
    if (isLoggedIn && userData) {
      // Validate that user is accessing appropriate pages
      const currentRole = userData.role.toLowerCase();
      
      // Define role-specific allowed pages
      const rolePageAccess = {
        customer: ['home', 'product-detail', 'cart', 'favorites', 'checkout', 'order-tracking', 'order-history', 'profile'],
        admin: ['admin', 'admin-feedback', 'admin-address-validation'],
        vendor: ['vendor-dashboard'], // Vendor has its own full-screen dashboard
        security: ['security']
      };
      
      const allowedPages = rolePageAccess[currentRole as keyof typeof rolePageAccess] || ['home'];
      
      // If current page is not allowed for this role, redirect
      if (!allowedPages.includes(currentPage)) {
        redirectUnauthorized();
      }
    }
  }, [currentPage, isLoggedIn, userData]);
  useEffect(() => {
    const loadProducts = async () => {
      console.log('Testing backend connectivity...');
      try {
        const isBackendUp = await testBackend();
        console.log('Backend test result:', isBackendUp);
        
        if (!isBackendUp) {
          console.error('Backend is not accessible at http://127.0.0.1:8000');
          return;
        }
        
        console.log('Backend is accessible, loading products...');
        const products = await getAllProducts();
        console.log('getAllProducts returned:', products);
        console.log('Products array length:', products?.length);
        
        if (products && products.length > 0) {
          console.log('Setting product data with', products.length, 'products');
          setProductData(products);
        } else {
          console.error('No products returned from getAllProducts');
        }
      } catch (error) {
        console.error('Error in loadProducts:', error);
      }
    };
    loadProducts();
  }, []);

  // Filter products based on search and category
  const filteredProducts = useMemo(() => {
    console.log('=== FILTERING DEBUG ===');
    console.log('productData length:', productData.length);
    console.log('hasSearched:', hasSearched);
    console.log('searchQuery:', searchQuery);
    console.log('selectedCategory:', selectedCategory);
    console.log('userInterests:', userInterests);
    
    let products = [...productData];
    console.log('Initial products:', products.length);

    // If user has searched, show search results without category filtering
    if (hasSearched && searchQuery.trim() !== '') {
      console.log('Showing search results without category filter');
      return products;
    }

    // Filter by category only when not searching
    if (selectedCategory === 'For You') {
      // Show products based on user interests
      const beforeFilter = products.length;
      products = products.filter(p => {
        const matches = userInterests.includes(p.category);
        console.log(`Product ${p.name} category ${p.category} matches interests:`, matches);
        return matches;
      });
      console.log(`For You filter: ${beforeFilter} -> ${products.length}`);
    } else if (selectedCategory === 'Best Offers') {
      // Show only products with discounts
      products = products.filter(p => p.discount && p.discount > 0);
      // Sort by highest discount
      products.sort((a, b) => (b.discount || 0) - (a.discount || 0));
      console.log('Best Offers filter applied');
    } else if (selectedCategory !== 'For You') {
      // For other categories, products are already filtered by backend
      console.log('Other category selected, no additional filtering');
    }

    console.log('Final filtered products:', products.length);
    console.log('=== END FILTERING DEBUG ===');
    return products;
  }, [searchQuery, selectedCategory, hasSearched, productData]);

  // Get recommendations (products from different categories)
  const finalRecommendations = useMemo(() => {
    if (!selectedProduct) return [];
    
    // Use recommendation agent results for logged in users
    if (isLoggedIn && userData && recommendations.length > 0) {
      return recommendations;
    }
    
    // Fallback to category-based recommendations for non-logged users
    const sameCategory = productData.filter(
      p => p.category === selectedProduct.category && p.id !== selectedProduct.id
    );
    
    if (sameCategory.length < 6) {
      const otherProducts = productData.filter(
        p => p.category !== selectedProduct.category && p.id !== selectedProduct.id
      );
      return [...sameCategory, ...otherProducts].slice(0, 6);
    }
    
    return sameCategory.slice(0, 6);
  }, [selectedProduct, productData, isLoggedIn, userData, recommendations]);

  // Get cart recommendations based on cart items
  const cartRecommendations = useMemo(() => {
    if (cartItems.length === 0) return [];
    
    // For logged-in users, use personalization agent for cart recommendations
    if (isLoggedIn && userData && recommendations.length > 0) {
      // Filter out items already in cart
      const cartItemIds = new Set(cartItems.map(item => item.product.id));
      return recommendations.filter(p => !cartItemIds.has(p.id)).slice(0, 6);
    }
    
    // Fallback to category-based recommendations for non-logged users
    const cartCategories = [...new Set(cartItems.map(item => item.product.category))];
    const cartItemIds = new Set(cartItems.map(item => item.product.id));
    const recommendedProducts = productData.filter(
      p => cartCategories.includes(p.category) && !cartItemIds.has(p.id)
    );
    
    if (recommendedProducts.length < 6) {
      const otherProducts = productData.filter(
        p => !cartCategories.includes(p.category) && !cartItemIds.has(p.id)
      );
      return [...recommendedProducts, ...otherProducts].slice(0, 6);
    }
    
    return recommendedProducts.slice(0, 6);
  }, [cartItems, productData, isLoggedIn, userData, recommendations]);

  // Handle search submit
  const handleSearchSubmit = async () => {
    if (searchQuery.trim()) {
      console.log('Submitting search for:', searchQuery);
      setIsSearching(true);
      const results = await searchProducts(searchQuery, userData?.id);
      console.log('Search results received:', results.length, 'products');
      if (results.length > 0) {
        setProductData(results);
        console.log('Product data updated with search results');
      } else {
        console.log('No results found, keeping current data');
      }
      setIsSearching(false);
    }
    setHasSearched(true);
    setCurrentPage('home');
  };

  // Handle category selection
  const handleCategorySelect = async (category: string) => {
    setSelectedCategory(category);
    setHasSearched(false);
    setCurrentPage('home');
    setIsLoadingCategory(true);
    
    try {
      if (category === 'For You') {
        // Always show all products for "For You" category
        const products = await getAllProducts();
        setProductData(products);
      } else if (category === 'Best Offers') {
        // Get discounted products from stakeholder discount table
        const products = await getDiscountedProducts();
        setProductData(products);
      } else if (category === 'Clothing') {
        // Get products from apparel category
        const products = await getProductsByCategory('apparel', userData?.id);
        setProductData(products);
      } else {
        // Use backend category filtering for all other categories
        const products = await getProductsByCategory(category, userData?.id);
        setProductData(products);
      }
    } finally {
      setIsLoadingCategory(false);
    }
  };

  // Handle search change
  const handleSearchChange = async (query: string) => {
    setSearchQuery(query);
    if (query.trim() === '') {
      setHasSearched(false);
      const products = await getAllProducts();
      setProductData(products);
    }
  };

  // Role-based access control
  const hasRoleAccess = (requiredRole: string) => {
    if (!isLoggedIn || !userData) return false;
    return userData.role.toLowerCase() === requiredRole.toLowerCase();
  };

  // Redirect unauthorized users
  const redirectUnauthorized = () => {
    if (isLoggedIn && userData) {
      switch (userData.role.toLowerCase()) {
        case 'customer':
          setCurrentPage('home');
          break;
        case 'admin':
          setCurrentPage('admin');
          break;
        case 'vendor':
          // Vendor dashboard is handled in render
          break;
        case 'security':
          setCurrentPage('security');
          break;
        default:
          setCurrentPage('home');
      }
    } else {
      setCurrentPage('sign-in');
    }
  };
  // Handle sign up
  const handleSignUp = (userData: UserData) => {
    setUserData(userData);
    setIsLoggedIn(true);
    
    // Navigate based on user role - strict role-based routing
    switch (userData.role.toLowerCase()) {
      case 'customer':
        setCurrentPage('home');
        break;
      case 'admin':
        setCurrentPage('admin');
        break;
      case 'vendor':
        // Vendor dashboard is handled separately in the render logic
        setCurrentPage('home'); // This will be overridden by vendor dashboard
        break;
      case 'security':
        setCurrentPage('security');
        break;
      default:
        // Fallback - logout user if role is not recognized
        handleLogout();
        alert('Invalid user role. Please contact administrator.');
        return;
    }
    
    // Show success message
    console.log(`Successfully signed up as ${userData.role}: ${userData.name}`);
  };

  // Handle sign in
  const handleSignIn = (userData: UserData) => {
    setUserData(userData);
    setIsLoggedIn(true);
    
    // Navigate based on user role - strict role-based routing
    switch (userData.role.toLowerCase()) {
      case 'customer':
        setCurrentPage('home');
        break;
      case 'admin':
        setCurrentPage('admin');
        break;
      case 'vendor':
        // Vendor dashboard is handled separately in the render logic
        setCurrentPage('home'); // This will be overridden by vendor dashboard
        break;
      case 'security':
        setCurrentPage('security');
        break;
      default:
        // Fallback - logout user if role is not recognized
        handleLogout();
        alert('Invalid user role. Please contact administrator.');
        return;
    }
    
    // Show success message
    console.log(`Successfully signed in as ${userData.role}: ${userData.name}`);
  };

  // Handle admin option selection
  const handleAdminOptionSelect = (option: 'feedback' | 'address-validation') => {
    if (option === 'feedback') {
      setCurrentPage('admin-feedback');
    } else if (option === 'address-validation') {
      setCurrentPage('admin-address-validation');
    }
  };

  // Handle back to admin dashboard
  const handleBackToAdminDashboard = () => {
    setCurrentPage('admin');
  };

  // Handle logout
  const handleLogout = () => {
    setIsLoggedIn(false);
    setUserData(null);
    setCartItems([]);
    setFavorites([]);
    setCurrentPage('home');
  };

  // Handle product click - Navigate to product detail page
  const handleProductClick = (product: Product) => {
    setSelectedProduct(product);
    setCurrentPage('product-detail');
    setViewedProducts(prev => new Set([...prev, product.id]));
    window.scrollTo(0, 0);
  };

  // Handle add to cart from product card
  const handleAddToCartQuick = (product: Product) => {
    if (!isLoggedIn) {
      alert('Please sign in to add items to cart');
      setCurrentPage('sign-in');
      return;
    }
    handleProductClick(product);
  };

  // Handle add to cart from detail page
  const handleAddToCart = async (
    product: Product,
    quantity: number,
    selectedColor?: string,
    selectedSize?: string
  ) => {
    if (!isLoggedIn || !userData) {
      alert('Please sign in to add items to cart');
      setCurrentPage('sign-in');
      return;
    }

    try {
      console.log('DEBUG App.tsx: Adding to cart:', product.id, 'quantity:', quantity);
      // Add to database
      const success = await addToCart(userData.id, product.id, quantity, selectedColor, selectedSize);
      console.log('DEBUG App.tsx: Add to cart API success:', success);
      
      if (success) {
        // Reload cart from database instead of updating local state
        console.log('DEBUG App.tsx: Reloading cart from database after add');
        const updatedCartItems = await getCart(userData.id);
        
        // Transform cart items to match frontend format
        const transformedItems: CartItem[] = [];
        for (const item of updatedCartItems) {
          try {
            const productResponse = await fetch(`http://127.0.0.1:8000/api/products/details`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ sku: item.product_id, user_id: userData.id })
            });
            
            if (productResponse.ok) {
              const productData = await productResponse.json();
              if (productData.success && productData.product) {
                const productDetails = transformProduct(productData.product);
                transformedItems.push({
                  product: productDetails,
                  quantity: item.quantity,
                  selectedColor: item.selected_color,
                  selectedSize: item.selected_size
                });
              }
            }
          } catch (error) {
            console.error('Failed to load product details:', error);
          }
        }
        
        console.log('DEBUG App.tsx: Reloaded cart items:', transformedItems.length);
        setCartItems(transformedItems);

        // Trigger cart management multi-agent system
        try {
          await fetch(`http://127.0.0.1:8000/recommendations/${userData.id}`);
          console.log('Cart management agent triggered');
        } catch (error) {
          console.error('Failed to trigger cart management agent:', error);
        }

        // Show success message
        alert(`Added ${quantity} ${product.name} to cart!`);
      } else {
        alert('Failed to add item to cart. Please try again.');
      }
    } catch (error) {
      console.error('Add to cart error:', error);
      alert('Failed to add item to cart. Please try again.');
    }
  };

  // Handle buy now - Navigate to checkout
  const handleBuyNow = (
    product: Product,
    quantity: number,
    selectedColor?: string,
    selectedSize?: string
  ) => {
    if (!isLoggedIn) {
      alert('Please sign in to continue');
      setCurrentPage('sign-in');
      return;
    }

    setCheckoutData({ product, quantity, selectedColor, selectedSize });
    setCurrentPage('checkout');
    window.scrollTo(0, 0);
  };

  // Update cart item quantity
  const handleUpdateQuantity = async (productId: number, newQuantity: number) => {
    if (newQuantity < 1 || !userData) return;
    
    try {
      // Find the cart item to get color/size info
      const cartItem = cartItems.find(item => item.product.id === productId.toString());
      if (!cartItem) return;
      
      const success = await updateCartQuantity(
        userData.id, 
        productId.toString(), 
        newQuantity, 
        cartItem.selectedColor, 
        cartItem.selectedSize
      );
      
      if (success) {
        setCartItems(
          cartItems.map(item =>
            item.product.id === productId.toString()
              ? { ...item, quantity: newQuantity }
              : item
          )
        );
      } else {
        alert('Failed to update cart. Please try again.');
      }
    } catch (error) {
      console.error('Update cart error:', error);
      alert('Failed to update cart. Please try again.');
    }
  };

  // Remove item from cart
  const handleRemoveItem = async (productId: number) => {
    if (!userData) return;
    
    try {
      // Find the cart item to get color/size info
      const cartItem = cartItems.find(item => item.product.id === productId.toString());
      if (!cartItem) return;
      
      const success = await removeFromCart(
        userData.id, 
        productId.toString(), 
        cartItem.selectedColor, 
        cartItem.selectedSize
      );
      
      if (success) {
        setCartItems(cartItems.filter(item => item.product.id !== productId.toString()));
      } else {
        alert('Failed to remove item from cart. Please try again.');
      }
    } catch (error) {
      console.error('Remove from cart error:', error);
      alert('Failed to remove item from cart. Please try again.');
    }
  };

  // Handle checkout
  const handleCheckout = () => {
    if (!isLoggedIn) {
      alert('Please sign in to checkout');
      setCurrentPage('sign-in');
      return;
    }
    alert('Proceeding to checkout... (Feature not implemented in demo)');
  };

  // Handle place order
  const handlePlaceOrder = async (paymentMethod: string) => {
    if (!checkoutData || !userData) return;

    // Clear checkout data and navigate to order tracking
    setCheckoutData(null);
    setCurrentPage('order-tracking');
    window.scrollTo(0, 0);
  };

  // Handle submit review
  const handleSubmitReview = async (productId: number, rating: number, comment: string) => {
    if (!isLoggedIn || !userData) {
      alert('Please sign in to write a review');
      return;
    }

    const product = productData.find(p => p.id === productId.toString());
    if (!product) {
      alert('Product not found');
      return;
    }

    const success = await submitProductReview(
      productId.toString(),
      product.name,
      product.brand || '',
      product.category,
      rating,
      comment,
      userData.name // Pass the username from logged-in user data
    );

    if (success) {
      // Reload reviews for the product
      const reviews = await getProductReviews(productId.toString());
      
      // Update product data
      setProductData(prev =>
        prev.map(p =>
          p.id === productId.toString()
            ? { ...p, reviews }
            : p
        )
      );

      // Update selected product if it's the same
      if (selectedProduct && selectedProduct.id === productId.toString()) {
        setSelectedProduct({
          ...selectedProduct,
          reviews
        });
      }

      alert('Thank you for your review!');
    } else {
      alert('Failed to submit review. Please try again.');
    }
  };

  // Handle return request
  const handleReturnRequest = async (orderId: number, reason: string) => {
    try {
      const response = await fetch('http://127.0.0.1:8000/returns/initiate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          order_id: orderId,
          reason: reason
        })
      });
      
      if (response.ok) {
        return true;
      } else {
        throw new Error('Failed to submit return request');
      }
    } catch (error) {
      console.error('Return request error:', error);
      throw error;
    }
  };
  
  // Poll for return status updates
  useEffect(() => {
    if (!isLoggedIn || userData?.role !== 'customer') return;
    
    const pollReturnStatus = async () => {
      try {
        const response = await fetch('http://127.0.0.1:8000/api/store-manager/returns');
        if (response.ok) {
          const data = await response.json();
          // Handle return status updates if needed
        }
      } catch (error) {
        console.error('Error polling return status:', error);
      }
    };
    
    // Poll every 30 seconds
    const interval = setInterval(pollReturnStatus, 30000);
    pollReturnStatus(); // Initial call
    
    return () => clearInterval(interval);
  }, [isLoggedIn, userData]);

  const handleToggleFavorite = async (product: Product) => {
    if (!isLoggedIn || !userData) {
      alert('Please sign in to add favorites');
      setCurrentPage('sign-in');
      return;
    }

    const isFavorite = favorites.some(fav => fav.id === product.id);
    const productId = parseInt(product.id);
    console.log('DEBUG App.tsx: Toggle favorite for product', productId, 'isFavorite:', isFavorite);
    
    try {
      if (isFavorite) {
        const success = await removeFromWishlist(userData.id, productId);
        if (success) {
          setFavorites(favorites.filter(fav => fav.id !== product.id));
          console.log('DEBUG App.tsx: Removed from favorites');
        } else {
          alert('Failed to remove from wishlist. Please try again.');
        }
      } else {
        const success = await addToWishlist(userData.id, productId);
        console.log('DEBUG App.tsx: Add to wishlist success:', success);
        if (success) {
          setFavorites([...favorites, product]);
          console.log('DEBUG App.tsx: Added to favorites, new count:', favorites.length + 1);
        } else {
          alert('Failed to add to wishlist. Please try again.');
        }
      }
    } catch (error) {
      console.error('Wishlist error:', error);
      alert('Failed to update wishlist. Please try again.');
    }
  };

  const handleRemoveFavorite = async (product: Product) => {
    if (!userData) return;
    
    const productId = parseInt(product.id);
    try {
      const success = await removeFromWishlist(userData.id, productId);
      if (success) {
        setFavorites(favorites.filter(fav => fav.id !== product.id));
      } else {
        alert('Failed to remove from wishlist. Please try again.');
      }
    } catch (error) {
      console.error('Remove from wishlist error:', error);
      alert('Failed to remove from wishlist. Please try again.');
    }
  };

  // Handle user profile options
  const handleProfileOptionClick = (option: string) => {
    setIsUserDropdownOpen(false);
    
    if (option === 'logout') {
      handleLogout();
      return;
    }
    
    if (option === 'profile') {
      setCurrentPage('profile');
      window.scrollTo(0, 0);
      return;
    }
    
    if (option === 'addresses') {
      setShowAddressModal(true);
      return;
    }
    
    if (option === 'wishlist') {
      setCurrentPage('favorites');
      window.scrollTo(0, 0);
      return;
    }
    
    if (option === 'track-order') {
      setCurrentPage('order-tracking');
      window.scrollTo(0, 0);
      return;
    }
    
    if (option === 'orders') {
      setCurrentPage('order-history');
      window.scrollTo(0, 0);
      return;
    }
    
    alert(`${option} feature not implemented in demo`);
  };

  // Get total cart count
  const cartCount = cartItems.reduce((sum, item) => sum + item.quantity, 0);
  console.log('DEBUG App.tsx: Cart count calculation:', cartItems.length, 'unique items,', cartCount, 'total quantity');

  // Navigate to cart page
  const handleCartClick = () => {
    if (!isLoggedIn) {
      alert('Please sign in to view cart');
      setCurrentPage('sign-in');
      return;
    }
    setCurrentPage('cart');
    window.scrollTo(0, 0);
  };

  // Navigate to favorites page
  const handleFavoritesClick = () => {
    if (!isLoggedIn) {
      alert('Please sign in to view favorites');
      setCurrentPage('sign-in');
      return;
    }
    setCurrentPage('favorites');
    window.scrollTo(0, 0);
  };

  // Navigate to sign in page
  const handleSignInClick = () => {
    setCurrentPage('sign-in');
    window.scrollTo(0, 0);
  };

  // Navigate to sign up page
  const handleSignUpClick = () => {
    setCurrentPage('sign-up');
    window.scrollTo(0, 0);
  };

  // Navigate back to home
  const handleBackToHome = () => {
    setCurrentPage('home');
    window.scrollTo(0, 0);
  };

  // Navigate back to product detail from checkout
  const handleBackToProduct = () => {
    setCurrentPage('product-detail');
    window.scrollTo(0, 0);
  };

  // Track order from history
  const handleTrackOrder = (orderId: string) => {
    // Navigate to order tracking with the specific order ID
    setCurrentPage('order-tracking');
    window.scrollTo(0, 0);
  };

  // Render current page
  const renderPage = () => {
    switch (currentPage) {
      case 'sign-in':
        return (
          <SignInPage
            onSignIn={handleSignIn}
            onBack={handleBackToHome}
            onSignUpClick={handleSignUpClick}
          />
        );

      case 'sign-up':
        return (
          <SignUpPage
            onSignUp={handleSignUp}
            onBack={handleBackToHome}
          />
        );

      case 'admin':
        if (!hasRoleAccess('admin')) {
          redirectUnauthorized();
          return null;
        }
        return (
          <AdminDashboard
            onSelectOption={handleAdminOptionSelect}
            onLogout={handleLogout}
          />
        );

      case 'admin-feedback':
        if (!hasRoleAccess('admin')) {
          redirectUnauthorized();
          return null;
        }
        return <FeedbackAnalysisPage onBack={handleBackToAdminDashboard} />;

      case 'admin-address-validation':
        if (!hasRoleAccess('admin')) {
          redirectUnauthorized();
          return null;
        }
        return (
          <AddressValidation
            onBack={handleBackToAdminDashboard}
          />
        );

      case 'security':
        if (!hasRoleAccess('security')) {
          redirectUnauthorized();
          return null;
        }
        return (
          <SecurityManagement
            onLogout={handleLogout}
          />
        );

      case 'product-detail':
        if (!selectedProduct) {
          setCurrentPage('home');
          return null;
        }
        return (
          <ProductDetailPage
            product={selectedProduct}
            recommendations={finalRecommendations}
            onBack={handleBackToHome}
            onAddToCart={handleAddToCart}
            onProductClick={handleProductClick}
            onAddToCartQuick={handleAddToCartQuick}
            onToggleFavorite={handleToggleFavorite}
            isFavorite={favorites.some(fav => fav.id === selectedProduct.id)}
            onBuyNow={handleBuyNow}
            onSubmitReview={handleSubmitReview}
            isLoggedIn={isLoggedIn}
            viewedProducts={viewedProducts}
            isLoadingRecommendations={isLoadingRecommendations}
          />
        );

      case 'cart':
        return (
          <CartPage
            onBack={handleBackToHome}
            cartItems={cartItems}
            onUpdateQuantity={handleUpdateQuantity}
            onRemoveItem={handleRemoveItem}
            onCheckout={handleCheckout}
            recommendations={cartRecommendations}
            onProductClick={handleProductClick}
            onAddToCart={handleAddToCartQuick}
            viewedProducts={viewedProducts}
          />
        );

      case 'favorites':
        return (
          <FavoritesPage
            onBack={handleBackToHome}
            favorites={favorites}
            onProductClick={handleProductClick}
            onAddToCart={handleAddToCartQuick}
            onRemoveFavorite={handleRemoveFavorite}
          />
        );

      case 'checkout':
        if (!checkoutData) {
          setCurrentPage('home');
          return null;
        }
        return (
          <CheckoutPage
            onBack={handleBackToProduct}
            product={checkoutData.product}
            quantity={checkoutData.quantity}
            selectedColor={checkoutData.selectedColor}
            selectedSize={checkoutData.selectedSize}
            onPlaceOrder={handlePlaceOrder}
            userData={userData}
          />
        );

      case 'profile':
        return (
          <UserProfile
            onBack={handleBackToHome}
            userData={userData}
            onUpdateUser={setUserData}
          />
        );

      case 'order-tracking':
        return (
          <OrderTrackingPage
            onBack={handleBackToHome}
            userData={userData}
          />
        );

      case 'order-history':
        return (
          <OrderHistoryPage
            onBack={handleBackToHome}
            onTrackOrder={handleTrackOrder}
            userData={userData}
          />
        );

      case 'home':
      default:
        return (
          <>
            {/* Category Navigation */}
            <CategoryNav
              categories={categories}
              selectedCategory={selectedCategory}
              onCategorySelect={handleCategorySelect}
            />

            {/* Main Content */}
            <div className="max-w-7xl mx-auto px-4 py-8">
              {/* Page Title */}
              <div className="mb-6">
                <h2 className="mb-2">
                  {hasSearched && searchQuery
                    ? `Search Results for "${searchQuery}"`
                    : selectedCategory}
                </h2>
                <p className="text-gray-600">
                  {selectedCategory === 'For You'
                    ? 'Personalized recommendations based on your interests'
                    : selectedCategory === 'Best Offers'
                    ? 'Amazing deals and discounts just for you'
                    : selectedCategory === 'Trending'
                    ? 'Hot products trending right now'
                    : `Explore our ${selectedCategory.toLowerCase()} collection`}
                </p>
              </div>

              {/* Product Grid - 3 per row */}
              {isSearching || isLoadingCategory ? (
                <div className="flex justify-center items-center py-12">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
                  <span className="ml-3 text-gray-600">
                    {isSearching ? 'Searching products...' : 'Loading products...'}
                  </span>
                </div>
              ) : filteredProducts.length === 0 ? (
                <div className="text-center py-12 bg-white rounded-lg">
                  <p className="text-gray-500 mb-4">No products found.</p>
                  <button
                    onClick={() => {
                      setSearchQuery('');
                      setSelectedCategory('For You');
                      setHasSearched(false);
                    }}
                    className="text-blue-600 hover:underline"
                  >
                    Clear filters and browse all products
                  </button>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {filteredProducts.map((product) => (
                    <ProductCard
                      key={product.id}
                      product={product}
                      onProductClick={handleProductClick}
                      onToggleFavorite={handleToggleFavorite}
                      isFavorite={favorites.some(fav => fav.id === product.id)}
                      showAddToCart={false}
                    />
                  ))}
                </div>
              )}
            </div>

            {/* Footer */}
            <footer className="bg-gray-900 text-white mt-16">
              <div className="max-w-7xl mx-auto px-4 py-12">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
                  <div>
                    <h3 className="mb-4">About ShopHub</h3>
                    <p className="text-gray-400 text-sm">
                      Your one-stop destination for all your shopping needs. Quality products at great prices.
                    </p>
                  </div>
                  <div>
                    <h3 className="mb-4">Customer Service</h3>
                    <ul className="space-y-2 text-sm text-gray-400">
                      <li><a href="#" className="hover:text-white">Contact Us</a></li>
                      <li><a href="#" className="hover:text-white">Track Order</a></li>
                      <li><a href="#" className="hover:text-white">Returns</a></li>
                      <li><a href="#" className="hover:text-white">FAQ</a></li>
                    </ul>
                  </div>
                  <div>
                    <h3 className="mb-4">Quick Links</h3>
                    <ul className="space-y-2 text-sm text-gray-400">
                      <li><a href="#" className="hover:text-white">Privacy Policy</a></li>
                      <li><a href="#" className="hover:text-white">Terms of Service</a></li>
                      <li><a href="#" className="hover:text-white">Shipping Info</a></li>
                      <li><a href="#" className="hover:text-white">Careers</a></li>
                    </ul>
                  </div>
                  <div>
                    <h3 className="mb-4">Newsletter</h3>
                    <p className="text-gray-400 text-sm mb-3">
                      Subscribe for exclusive deals and updates!
                    </p>
                    <input
                      type="email"
                      placeholder="Your email"
                      className="w-full px-3 py-2 rounded bg-gray-800 text-white border border-gray-700 focus:outline-none focus:border-blue-500 mb-2"
                    />
                    <button className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700">
                      Subscribe
                    </button>
                  </div>
                </div>
                <div className="border-t border-gray-800 mt-8 pt-8 text-center text-sm text-gray-400">
                  <p>&copy; 2024 ShopHub. All rights reserved.</p>
                </div>
              </div>
            </footer>
          </>
        );
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Vendor Dashboard - Full Screen */}
      {isLoggedIn && userData?.role === 'vendor' && hasRoleAccess('vendor') ? (
        <VendorDashboard onLogout={handleLogout} />
      ) : isLoggedIn && userData?.role === 'vendor' && !hasRoleAccess('vendor') ? (
        (() => {
          redirectUnauthorized();
          return null;
        })()
      ) : isLoggedIn && (userData?.role === 'admin' || userData?.role === 'security') && 
        (currentPage === 'admin' || currentPage === 'admin-feedback' || currentPage === 'admin-address-validation' || currentPage === 'security') ? (
        renderPage()
      ) : (
        <>
          {/* Header - Always visible except on sign-in page and admin/security pages */}
          {currentPage !== 'sign-in' && 
           currentPage !== 'admin' && 
           currentPage !== 'admin-feedback' && 
           currentPage !== 'admin-address-validation' && 
           currentPage !== 'security' && (
            <Header
              searchQuery={searchQuery}
              onSearchChange={handleSearchChange}
              onSearchSubmit={handleSearchSubmit}
              cartCount={cartCount}
              onCartClick={handleCartClick}
              onUserClick={() => setIsUserDropdownOpen(!isUserDropdownOpen)}
              userDropdownOpen={isUserDropdownOpen}
              onUserDropdownClose={() => setIsUserDropdownOpen(false)}
              onProfileOptionClick={handleProfileOptionClick}
              favoritesCount={favorites.length}
              onFavoritesClick={handleFavoritesClick}
              isLoggedIn={isLoggedIn}
              onSignInClick={handleSignInClick}
              userName={userData?.name}
            />
          )}

          {/* Render current page */}
          {renderPage()}

          {/* Address Modal */}
          <AddressModal
            isOpen={showAddressModal}
            onClose={() => setShowAddressModal(false)}
            userData={userData}
            onUpdateUser={setUserData}
          />
        </>
      )}
    </div>
  );
}
