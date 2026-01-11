/**
 * Data Service
 * 
 * Manages data fetching with fallback to mock data when backend is unavailable.
 * This ensures the frontend works even when the backend is down.
 */

import { 
  searchProducts as apiSearchProducts,
  getProductsByCategory as apiGetProductsByCategory,
  getProductsByPriceRange as apiGetProductsByPriceRange,
  getProductDetails as apiGetProductDetails,
  listAllProducts as apiListAllProducts,
  getRecommendations as apiGetRecommendations,
  trackInteraction as apiTrackInteraction,
  checkBackendHealth,
  apiConfig,
  Product
} from './api';
import { mockProducts } from '../data/mockData';

// Track backend availability
let isBackendAvailable = false;
let lastHealthCheck = 0;
const HEALTH_CHECK_INTERVAL = 30000; // 30 seconds

/**
 * Check backend health with caching
 */
async function checkBackendAvailability(): Promise<boolean> {
  const now = Date.now();
  
  // Use cached result if recent
  if (now - lastHealthCheck < HEALTH_CHECK_INTERVAL) {
    return isBackendAvailable;
  }
  
  try {
    isBackendAvailable = await checkBackendHealth();
    lastHealthCheck = now;
    
    if (isBackendAvailable) {
      console.log('✅ Backend is available - using real data');
    } else {
      console.log('⚠️ Backend unavailable - using mock data');
    }
    
    return isBackendAvailable;
  } catch (error) {
    console.log('⚠️ Backend health check failed - using mock data');
    isBackendAvailable = false;
    lastHealthCheck = now;
    return false;
  }
}

/**
 * Filter mock products by search query
 */
function filterMockProductsBySearch(query: string): Product[] {
  if (!query.trim()) return mockProducts;
  
  const searchTerm = query.toLowerCase();
  return mockProducts.filter(product =>
    product.name.toLowerCase().includes(searchTerm) ||
    product.category.toLowerCase().includes(searchTerm) ||
    product.description.toLowerCase().includes(searchTerm) ||
    (product.brand && product.brand.toLowerCase().includes(searchTerm)) ||
    (product.features && product.features.some(feature => 
      feature.toLowerCase().includes(searchTerm)
    ))
  );
}

/**
 * Filter mock products by category
 */
function filterMockProductsByCategory(category: string): Product[] {
  if (category === 'For You') {
    // Return products from user interests (Electronics, Sports)
    return mockProducts.filter(p => ['Electronics', 'Sports'].includes(p.category));
  }
  
  if (category === 'Best Offers') {
    return mockProducts.filter(p => p.discount && p.discount > 0)
      .sort((a, b) => (b.discount || 0) - (a.discount || 0));
  }
  
  return mockProducts.filter(p => p.category === category);
}

/**
 * Filter mock products by price range
 */
function filterMockProductsByPriceRange(minPrice: number, maxPrice: number): Product[] {
  return mockProducts.filter(p => p.price >= minPrice && p.price <= maxPrice);
}

/**
 * Get mock product by ID
 */
function getMockProductById(id: string): Product | null {
  return mockProducts.find(p => p.id.toString() === id) || null;
}

/**
 * Get mock recommendations based on a product
 */
function getMockRecommendations(productId?: string, count: number = 6): Product[] {
  if (!productId) {
    // Return random products
    return mockProducts.slice(0, count);
  }
  
  const product = getMockProductById(productId);
  if (!product) {
    return mockProducts.slice(0, count);
  }
  
  // Get products from same category, excluding the current product
  const sameCategory = mockProducts.filter(
    p => p.category === product.category && p.id.toString() !== productId
  );
  
  // If not enough, add from other categories
  if (sameCategory.length < count) {
    const otherProducts = mockProducts.filter(
      p => p.category !== product.category && p.id.toString() !== productId
    );
    return [...sameCategory, ...otherProducts].slice(0, count);
  }
  
  return sameCategory.slice(0, count);
}

// Public API

/**
 * Search products with backend fallback
 */
export async function searchProducts(query: string, userId?: number): Promise<Product[]> {
  const backendAvailable = await checkBackendAvailability();
  
  if (backendAvailable && apiConfig.fallbackToMockData) {
    try {
      const results = await apiSearchProducts(query, userId);
      if (results.length > 0) {
        return results;
      }
    } catch (error) {
      console.warn('API search failed, falling back to mock data:', error);
    }
  }
  
  // Fallback to mock data
  return filterMockProductsBySearch(query);
}

/**
 * Get products by category with backend fallback
 */
export async function getProductsByCategory(category: string, userId?: number): Promise<Product[]> {
  const backendAvailable = await checkBackendAvailability();
  
  if (backendAvailable && apiConfig.fallbackToMockData) {
    try {
      const results = await apiGetProductsByCategory(category, userId);
      if (results.length > 0) {
        return results;
      }
    } catch (error) {
      console.warn('API category fetch failed, falling back to mock data:', error);
    }
  }
  
  // Fallback to mock data
  return filterMockProductsByCategory(category);
}

/**
 * Get products by price range with backend fallback
 */
export async function getProductsByPriceRange(minPrice: number, maxPrice: number, userId?: number): Promise<Product[]> {
  const backendAvailable = await checkBackendAvailability();
  
  if (backendAvailable && apiConfig.fallbackToMockData) {
    try {
      const results = await apiGetProductsByPriceRange(minPrice, maxPrice, userId);
      if (results.length > 0) {
        return results;
      }
    } catch (error) {
      console.warn('API price range fetch failed, falling back to mock data:', error);
    }
  }
  
  // Fallback to mock data
  return filterMockProductsByPriceRange(minPrice, maxPrice);
}

/**
 * Get product details with backend fallback
 */
export async function getProductDetails(id: string, userId?: number): Promise<Product | null> {
  const backendAvailable = await checkBackendAvailability();
  
  if (backendAvailable && apiConfig.fallbackToMockData) {
    try {
      const result = await apiGetProductDetails(id, userId);
      if (result) {
        return result;
      }
    } catch (error) {
      console.warn('API product details fetch failed, falling back to mock data:', error);
    }
  }
  
  // Fallback to mock data
  return getMockProductById(id);
}

/**
 * List all products with backend fallback
 */
export async function listAllProducts(limit: number = 20): Promise<Product[]> {
  const backendAvailable = await checkBackendAvailability();
  
  if (backendAvailable && apiConfig.fallbackToMockData) {
    try {
      const results = await apiListAllProducts(limit);
      if (results.length > 0) {
        return results;
      }
    } catch (error) {
      console.warn('API list products failed, falling back to mock data:', error);
    }
  }
  
  // Fallback to mock data
  return mockProducts.slice(0, limit);
}

/**
 * Get recommendations with backend fallback
 */
export async function getRecommendations(userId?: number, productId?: string, count: number = 6): Promise<Product[]> {
  const backendAvailable = await checkBackendAvailability();
  
  if (backendAvailable && userId && apiConfig.fallbackToMockData) {
    try {
      const results = await apiGetRecommendations(userId, count);
      if (results.length > 0) {
        return results;
      }
    } catch (error) {
      console.warn('API recommendations failed, falling back to mock data:', error);
    }
  }
  
  // Fallback to mock data
  return getMockRecommendations(productId, count);
}

/**
 * Track user interaction (best effort)
 */
export async function trackInteraction(userId: number, productId: string, interactionType: 'view' | 'cart_add' | 'purchase'): Promise<void> {
  const backendAvailable = await checkBackendAvailability();
  
  if (backendAvailable) {
    try {
      await apiTrackInteraction(userId, productId, interactionType);
    } catch (error) {
      console.warn('Failed to track interaction:', error);
      // Don't throw error for tracking failures
    }
  }
}

/**
 * Get backend status for UI display
 */
export async function getBackendStatus(): Promise<{ available: boolean; lastChecked: number }> {
  await checkBackendAvailability();
  return {
    available: isBackendAvailable,
    lastChecked: lastHealthCheck
  };
}

/**
 * Force backend health check
 */
export async function forceBackendHealthCheck(): Promise<boolean> {
  lastHealthCheck = 0; // Reset cache
  return await checkBackendAvailability();
}
