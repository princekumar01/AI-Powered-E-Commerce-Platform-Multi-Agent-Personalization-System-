/**
 * Product Image Mapping System
 * 
 * This file contains mappings from product SKUs to their corresponding images.
 * When products are fetched from the database, we use this mapping to assign
 * appropriate images to each product.
 */

export interface ProductImageMapping {
  [sku: string]: {
    primary: string;
    gallery?: string[];
    fallback?: string;
  };
}

// Default fallback images by category
export const categoryFallbacks: { [category: string]: string } = {
  'Electronics': 'https://images.unsplash.com/photo-1498049794561-7780e7231661?w=500&h=500&fit=crop',
  'Fashion': 'https://images.unsplash.com/photo-1445205170230-053b83016050?w=500&h=500&fit=crop',
  'Home & Kitchen': 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=500&h=500&fit=crop',
  'Sports': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500&h=500&fit=crop',
  'Beauty': 'https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=500&h=500&fit=crop',
  'Books': 'https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=500&h=500&fit=crop',
  'Trending': 'https://images.unsplash.com/photo-1560472354-b33ff0c44a43?w=500&h=500&fit=crop',
  'Best Offers': 'https://images.unsplash.com/photo-1607083206869-4c7672e72a8a?w=500&h=500&fit=crop'
};

// Product-specific image mappings for all 47 products
export const productImageMappings: ProductImageMapping = {
  // Electronics (15 products)
  '1': {
    primary: 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&h=500&fit=crop']
  },
  '2': {
    primary: 'https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?w=500&h=500&fit=crop']
  },
  '3': {
    primary: 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500&h=500&fit=crop']
  },
  '4': {
    primary: 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=500&h=500&fit=crop']
  },
  '5': {
    primary: 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500&h=500&fit=crop']
  },
  '6': {
    primary: 'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=500&h=500&fit=crop']
  },
  '7': {
    primary: 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=500&h=500&fit=crop']
  },
  '8': {
    primary: 'https://images.unsplash.com/photo-1606983340126-99ab4feaa64a?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1606983340126-99ab4feaa64a?w=500&h=500&fit=crop']
  },
  '9': {
    primary: 'https://images.unsplash.com/photo-1486401899868-0e435ed85128?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1486401899868-0e435ed85128?w=500&h=500&fit=crop']
  },
  '10': {
    primary: 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=500&h=500&fit=crop']
  },
  '11': {
    primary: 'https://images.unsplash.com/photo-1484704849700-f032a568e944?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1484704849700-f032a568e944?w=500&h=500&fit=crop']
  },
  '12': {
    primary: 'https://images.unsplash.com/photo-1498049794561-7780e7231661?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1498049794561-7780e7231661?w=500&h=500&fit=crop']
  },
  '13': {
    primary: 'https://images.unsplash.com/photo-1560472354-b33ff0c44a43?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1560472354-b33ff0c44a43?w=500&h=500&fit=crop']
  },
  '14': {
    primary: 'https://images.unsplash.com/photo-1542751371-adc38448a05e?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1542751371-adc38448a05e?w=500&h=500&fit=crop']
  },
  '15': {
    primary: 'https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=500&h=500&fit=crop']
  },

  // Fashion & Apparel (12 products)
  '16': {
    primary: 'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1551028719-00167b16eac5?w=500&h=500&fit=crop']
  },
  '17': {
    primary: 'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=500&h=500&fit=crop']
  },
  '18': {
    primary: 'https://images.unsplash.com/photo-1542272604-787c3835535d?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1542272604-787c3835535d?w=500&h=500&fit=crop']
  },
  '19': {
    primary: 'https://images.unsplash.com/photo-1521369909029-2afed882baee?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1521369909029-2afed882baee?w=500&h=500&fit=crop']
  },
  '20': {
    primary: 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=500&h=500&fit=crop']
  },
  '21': {
    primary: 'https://images.unsplash.com/photo-1506629905607-d405d7d3b0d2?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1506629905607-d405d7d3b0d2?w=500&h=500&fit=crop']
  },
  '22': {
    primary: 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=500&h=500&fit=crop']
  },
  '23': {
    primary: 'https://images.unsplash.com/photo-1445205170230-053b83016050?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1445205170230-053b83016050?w=500&h=500&fit=crop']
  },
  '24': {
    primary: 'https://images.unsplash.com/photo-1549298916-b41d501d3772?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1549298916-b41d501d3772?w=500&h=500&fit=crop']
  },
  '25': {
    primary: 'https://images.unsplash.com/photo-1544966503-7cc5ac882d5f?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1544966503-7cc5ac882d5f?w=500&h=500&fit=crop']
  },
  '26': {
    primary: 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500&h=500&fit=crop']
  },
  '27': {
    primary: 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&h=500&fit=crop']
  },

  // Home & Kitchen (8 products)
  '28': {
    primary: 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=500&h=500&fit=crop']
  },
  '29': {
    primary: 'https://images.unsplash.com/photo-1586201375761-83865001e31c?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1586201375761-83865001e31c?w=500&h=500&fit=crop']
  },
  '30': {
    primary: 'https://images.unsplash.com/photo-1594736797933-d0401ba2fe65?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1594736797933-d0401ba2fe65?w=500&h=500&fit=crop']
  },
  '31': {
    primary: 'https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=500&h=500&fit=crop']
  },
  '32': {
    primary: 'https://images.unsplash.com/photo-1585515656643-8bb2d4c4e7e8?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1585515656643-8bb2d4c4e7e8?w=500&h=500&fit=crop']
  },
  '33': {
    primary: 'https://images.unsplash.com/photo-1556228578-8c89e6adf883?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1556228578-8c89e6adf883?w=500&h=500&fit=crop']
  },
  '34': {
    primary: 'https://images.unsplash.com/photo-1571781926291-c477ebfd024b?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1571781926291-c477ebfd024b?w=500&h=500&fit=crop']
  },
  '35': {
    primary: 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=500&h=500&fit=crop']
  },

  // Beauty & Personal Care (5 products)
  '36': {
    primary: 'https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=500&h=500&fit=crop']
  },
  '37': {
    primary: 'https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=500&h=500&fit=crop']
  },
  '38': {
    primary: 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500&h=500&fit=crop']
  },
  '39': {
    primary: 'https://images.unsplash.com/photo-1540555700478-4be289fbecef?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1540555700478-4be289fbecef?w=500&h=500&fit=crop']
  },
  '40': {
    primary: 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500&h=500&fit=crop']
  },

  // Books & Media (4 products)
  '41': {
    primary: 'https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=500&h=500&fit=crop']
  },
  '42': {
    primary: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=500&h=500&fit=crop']
  },
  '43': {
    primary: 'https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=500&h=500&fit=crop']
  },
  '44': {
    primary: 'https://images.unsplash.com/photo-1512820790803-83ca734da794?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1512820790803-83ca734da794?w=500&h=500&fit=crop']
  },

  // Accessories & Outdoors (3 products)
  '45': {
    primary: 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&h=500&fit=crop']
  },
  '46': {
    primary: 'https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=500&h=500&fit=crop']
  },
  '47': {
    primary: 'https://images.unsplash.com/photo-1521369909029-2afed882baee?w=500&h=500&fit=crop',
    gallery: ['https://images.unsplash.com/photo-1521369909029-2afed882baee?w=500&h=500&fit=crop']
  }
};

/**
 * Get image for a product by SKU
 * Falls back to category-based image if specific mapping not found
 */
export function getProductImage(sku: string, category?: string): string {
  const mapping = productImageMappings[sku];
  if (mapping) {
    return mapping.primary;
  }
  
  // Fallback to category image
  if (category && categoryFallbacks[category]) {
    return categoryFallbacks[category];
  }
  
  // Ultimate fallback
  return 'https://images.unsplash.com/photo-1560472354-b33ff0c44a43?w=500&h=500&fit=crop';
}

/**
 * Get image gallery for a product by SKU
 */
export function getProductGallery(sku: string): string[] {
  const mapping = productImageMappings[sku];
  if (mapping && mapping.gallery) {
    return mapping.gallery;
  }
  
  // Return primary image as single item gallery
  return [getProductImage(sku)];
}

/**
 * Add or update product image mapping
 */
export function addProductImageMapping(sku: string, primary: string, gallery?: string[]): void {
  productImageMappings[sku] = {
    primary,
    gallery: gallery || [primary]
  };
}
