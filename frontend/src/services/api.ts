import { getProductImage } from '../utils/productImages';

const API_BASE = 'http://127.0.0.1:8000';

export interface BackendProduct {
  sku: string;
  name: string;
  brand?: string;
  category: string;
  price: number;
  currency?: string;
  description?: string;
  tags: string[];
  score?: number;
  stock_quantity?: number;
  status?: string;
}

export interface Product {
  id: string;
  name: string;
  category: string;
  price: number;
  description: string;
  image: string;
  brand?: string;
  inStock: boolean;
  rating: number;
  reviews: any[];
  features: string[];
  stockQuantity: number;
  currency?: string;
}

function transformProduct(bp: BackendProduct): Product {
  const isInStock = (bp.stock_quantity || 0) > 0 && bp.status === 'available';
  
  let frontendCategory = bp.category;
  if (bp.category && bp.category.toLowerCase() === 'apparel') {
    frontendCategory = 'Clothing';
  }
  
  return {
    id: bp.sku,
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
    stockQuantity: bp.stock_quantity || 0,
    currency: bp.currency || 'INR'
  };
}

export async function testBackend(): Promise<boolean> {
  try {
    console.log('testBackend: Calling', `${API_BASE}/`);
    const response = await fetch(`${API_BASE}/`);
    console.log('testBackend: Response status:', response.status, 'ok:', response.ok);
    return response.ok;
  } catch (error) {
    console.error('testBackend: Backend not accessible:', error);
    return false;
  }
}

export async function searchProducts(query: string, userId?: number): Promise<Product[]> {
  try {
    const response = await fetch(`${API_BASE}/api/products/search`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, user_id: userId })
    });
    
    if (!response.ok) return [];
    
    const data = await response.json();
    if (data.success && data.products && data.products.length > 0) {
      return data.products.map(transformProduct);
    }
    return [];
  } catch (error) {
    return [];
  }
}

export async function getAllProducts(): Promise<Product[]> {
  try {
    console.log('getAllProducts: Starting API call');
    console.log('API call: GET', `${API_BASE}/api/products/list?limit=200`);
    
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 10000); // 10 second timeout
    
    const response = await fetch(`${API_BASE}/api/products/list?limit=200`, {
      signal: controller.signal,
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    clearTimeout(timeoutId);
    console.log('getAllProducts: Response received:', response.status, response.statusText);
    
    if (!response.ok) {
      console.error('getAllProducts: API response not ok:', response.status, response.statusText);
      return [];
    }
    
    const data = await response.json();
    console.log('getAllProducts: Raw API response:', data);
    
    if (data.success && data.products && data.products.length > 0) {
      console.log('getAllProducts: Transforming', data.products.length, 'products');
      const transformed = data.products.map(transformProduct);
      console.log('getAllProducts: Transformed products:', transformed.slice(0, 2));
      return transformed;
    }
    console.log('getAllProducts: No products in response or success=false');
    return [];
  } catch (error) {
    if (error.name === 'AbortError') {
      console.error('getAllProducts: API request timed out after 10 seconds');
    } else {
      console.error('getAllProducts: fetch error:', error);
    }
    return [];
  }
}

export async function getRecommendations(userId: number): Promise<Product[]> {
  try {
    const response = await fetch(`${API_BASE}/recommendations/${userId}`);
    if (!response.ok) return [];
    
    const data = await response.json();
    if (data.recommended_product_ids && data.recommended_product_ids.length > 0) {
      const products = [];
      for (const productId of data.recommended_product_ids) {
        try {
          const productResponse = await fetch(`${API_BASE}/api/products/details`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sku: productId.toString(), user_id: userId })
          });
          
          if (productResponse.ok) {
            const productData = await productResponse.json();
            if (productData.success && productData.product) {
              products.push(transformProduct(productData.product));
            }
          }
        } catch (error) {
          console.warn(`Failed to fetch product ${productId}`);
        }
      }
      return products;
    }
    return [];
  } catch (error) {
    return [];
  }
}

export async function getProductReviews(productId: string): Promise<any[]> {
  try {
    const response = await fetch(`${API_BASE}/feedback/${productId}`);
    if (!response.ok) return [];
    
    const data = await response.json();
    if (data.reviews && data.reviews.length > 0) {
      return data.reviews.map((review: any, index: number) => ({
        id: index + 1,
        userName: review.username || 'Anonymous',
        rating: parseInt(review.rating) || 0,
        comment: review.review || '',
        date: review.created_at ? new Date(review.created_at).toISOString().split('T')[0] : new Date().toISOString().split('T')[0]
      }));
    }
    return [];
  } catch (error) {
    return [];
  }
}

export async function submitProductReview(productId: string, productName: string, brand: string, category: string, rating: number, review: string, username?: string): Promise<boolean> {
  try {
    const backendCategory = category.toLowerCase() === 'clothing' ? 'apparel' : category;
    
    const response = await fetch(`${API_BASE}/feedback`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        product_id: parseInt(productId),
        product_name: productName,
        brand: brand,
        category: backendCategory,
        rating: rating,
        review: review,
        username: username || 'Anonymous User'
      })
    });
    
    return response.ok;
  } catch (error) {
    return false;
  }
}

export async function getPaymentDiscounts(cartItems: any[], paymentMethod: string, userId: number): Promise<any> {
  try {
    const response = await fetch(`${API_BASE}/api/discounts/apply`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: userId,
        cart_items: cartItems,
        payment_method_type: paymentMethod
      })
    });
    
    if (!response.ok) return null;
    
    const data = await response.json();
    return data.success ? data : null;
  } catch (error) {
    return null;
  }
}

export async function getDiscountedProducts(): Promise<Product[]> {
  try {
    const allProducts = await getAllProducts();
    if (allProducts.length === 0) return [];
    
    const discountResponse = await fetch(`${API_BASE}/api/discounts/list`);
    
    if (discountResponse.ok) {
      const discountData = await discountResponse.json();
      
      if (discountData.success && discountData.discounts && discountData.discounts.length > 0) {
        const discountedProducts = [];
        
        for (const discount of discountData.discounts) {
          if (discount.scope_type === 'category' && discount.scope_value) {
            let categoryName = discount.scope_value;
            if (categoryName.toLowerCase() === 'apparel') {
              categoryName = 'Clothing';
            }
            
            const categoryProducts = allProducts.filter(p => 
              p.category.toLowerCase() === categoryName.toLowerCase()
            ).slice(0, 5);
            
            categoryProducts.forEach((product, index) => {
              const discountPercent = Math.round(discount.value * 100) / 100;
              const discountedPrice = discount.rule_type === 'percent' 
                ? product.price * (1 - discountPercent / 100)
                : product.price - discountPercent;
              
              discountedProducts.push({
                ...product,
                id: `${product.id}-discount-${discount.id}-${index}`,
                discount: discountPercent,
                discountType: discount.rule_type,
                originalPrice: product.price,
                price: Math.round(Math.max(0, discountedPrice) * 100) / 100
              });
            });
          }
        }
        
        if (discountedProducts.length > 0) {
          return discountedProducts;
        }
      }
    }
    
    return [];
  } catch (error) {
    return [];
  }
}

export async function getProductsByCategory(category: string, userId?: number): Promise<Product[]> {
  try {
    const backendCategory = category.toLowerCase() === 'clothing' ? 'apparel' : category;
    
    const response = await fetch(`${API_BASE}/api/products/category`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ category: backendCategory, user_id: userId })
    });
    
    if (!response.ok) return [];
    
    const data = await response.json();
    if (data.success && data.products && data.products.length > 0) {
      return data.products.map(transformProduct);
    }
    return [];
  } catch (error) {
    return [];
  }
}

export async function addToCart(userId: number, productId: string, quantity: number = 1, selectedColor?: string, selectedSize?: string): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/api/cart/add`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: userId,
        product_id: productId,
        quantity: quantity,
        selected_color: selectedColor,
        selected_size: selectedSize
      })
    });
    
    if (!response.ok) return false;
    
    const data = await response.json();
    return data.success;
  } catch (error) {
    return false;
  }
}

export async function getCart(userId: number): Promise<any[]> {
  try {
    const response = await fetch(`${API_BASE}/api/cart/${userId}`);
    if (!response.ok) return [];
    
    const data = await response.json();
    return data.items || [];
  } catch (error) {
    return [];
  }
}

export async function updateCartQuantity(userId: number, productId: string, quantity: number, selectedColor?: string, selectedSize?: string): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/api/cart/update`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: userId,
        product_id: productId,
        quantity: quantity,
        selected_color: selectedColor,
        selected_size: selectedSize
      })
    });
    
    if (!response.ok) return false;
    
    const data = await response.json();
    return data.success;
  } catch (error) {
    return false;
  }
}

export async function removeFromCart(userId: number, productId: string, selectedColor?: string, selectedSize?: string): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/api/cart/remove`, {
      method: 'DELETE',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: userId,
        product_id: productId,
        selected_color: selectedColor,
        selected_size: selectedSize
      })
    });
    
    if (!response.ok) return false;
    
    const data = await response.json();
    return data.success;
  } catch (error) {
    return false;
  }
}

export async function analyzeFeedback(productId: string): Promise<any> {
  try {
    const response = await fetch(`${API_BASE}/analyze/user/${productId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });
    
    if (!response.ok) return null;
    
    const data = await response.json();
    return data;
  } catch (error) {
    return null;
  }
}

export async function addToWishlist(userId: number, productId: number): Promise<boolean> {
  try {
    console.log(`DEBUG: Adding product ${productId} to wishlist for user ${userId}`);
    const response = await fetch(`${API_BASE}/api/wishlist/add`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId, product_id: productId })
    });
    
    console.log(`DEBUG: Add to wishlist response status: ${response.status}`);
    if (!response.ok) {
      console.log('DEBUG: Add to wishlist response not ok');
      return false;
    }
    
    const data = await response.json();
    console.log('DEBUG: Add to wishlist response data:', data);
    return data.success;
  } catch (error) {
    console.error('DEBUG: Add to wishlist error:', error);
    return false;
  }
}

export async function removeFromWishlist(userId: number, productId: number): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/api/wishlist/remove`, {
      method: 'DELETE',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId, product_id: productId })
    });
    
    if (!response.ok) return false;
    const data = await response.json();
    return data.success;
  } catch (error) {
    return false;
  }
}

export async function getWishlist(userId: number): Promise<Product[]> {
  try {
    console.log(`DEBUG: Fetching wishlist for user ${userId}`);
    const response = await fetch(`${API_BASE}/api/wishlist/${userId}`);
    console.log(`DEBUG: Wishlist response status: ${response.status}`);
    
    if (!response.ok) {
      console.log('DEBUG: Wishlist response not ok');
      return [];
    }
    
    const data = await response.json();
    console.log('DEBUG: Wishlist response data:', data);
    
    if (data.success && data.wishlist && data.wishlist.length > 0) {
      console.log(`DEBUG: Found ${data.wishlist.length} wishlist items`);
      const filteredItems = data.wishlist.filter((item: any) => item.product_details);
      console.log(`DEBUG: ${filteredItems.length} items have product details`);
      
      const transformedProducts = filteredItems.map((item: any) => {
        console.log('DEBUG: Transforming product:', item.product_details);
        return transformProduct(item.product_details);
      });
      
      console.log('DEBUG: Transformed products:', transformedProducts);
      return transformedProducts;
    }
    
    console.log('DEBUG: No wishlist items found or data structure issue');
    return [];
  } catch (error) {
    console.error('DEBUG: Wishlist fetch error:', error);
    return [];
  }
}

export async function checkWishlistStatus(userId: number, productId: number): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/api/wishlist/check`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId, product_id: productId })
    });
    
    if (!response.ok) return false;
    const data = await response.json();
    return data.success && data.in_wishlist;
  } catch (error) {
    return false;
  }
}
