// Product images mapped by category and keywords
const imageMap = {
  'Accessories': {
    'hat': 'https://images.unsplash.com/photo-1521369909029-2afed882baee?w=500',
    'beanie': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=500',
    'gloves': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=500',
    'wool': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=500',
    'winter': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=500',
    'warm': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=500',
    'backpack': 'https://images.unsplash.com/photo-1581605405669-fcdf81165afa?w=500',
    'leather': 'https://images.unsplash.com/photo-1581605405669-fcdf81165afa?w=500',
    'laptop': 'https://images.unsplash.com/photo-1581605405669-fcdf81165afa?w=500',
    'default': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500'
  },
  'Apparel': {
    'jacket': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=500',
    'leggings': 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?w=500',
    'fleece': 'https://images.unsplash.com/photo-1594633312681-425c7b97ccd1?w=500',
    'dress': 'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=500',
    'thermal': 'https://images.unsplash.com/photo-1506629905607-d405d7d3b0d2?w=500',
    'winter': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=500',
    'warm': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=500',
    'insulated': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=500',
    'default': 'https://images.unsplash.com/photo-1445205170230-053b83016050?w=500'
  },
  'Outdoors': {
    'backpack': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500',
    'bottle': 'https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=500',
    'hiking': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500',
    'steel': 'https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=500',
    'water': 'https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=500',
    'default': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500'
  },
  'Electronics': {
    'headphone': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500',
    'earbuds': 'https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?w=500',
    'laptop': 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500',
    'phone': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=500',
    'default': 'https://images.unsplash.com/photo-1498049794561-7780e7231661?w=500'
  },
  'Fashion': {
    'shirt': 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=500',
    'jacket': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=500',
    'dress': 'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=500',
    'default': 'https://images.unsplash.com/photo-1445205170230-053b83016050?w=500'
  },
  'Home & Kitchen': {
    'blanket': 'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=500',
    'heated': 'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=500',
    'electric': 'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=500',
    'pillow': 'https://images.unsplash.com/photo-1631049307264-da0ec9d70304?w=500',
    'knife': 'https://images.unsplash.com/photo-1593618998160-e34014e67546?w=500',
    'chef': 'https://images.unsplash.com/photo-1593618998160-e34014e67546?w=500',
    'coffee': 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=500',
    'kitchen': 'https://images.unsplash.com/photo-1586201375761-83865001e31c?w=500',
    'default': 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=500'
  },
  'Sports': {
    'dumbbell': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500',
    'dumbbells': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500',
    'resistance': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500',
    'bands': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500',
    'gym': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500',
    'yoga': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500',
    'fitness': 'https://images.unsplash.com/photo-1544966503-7cc5ac882d5f?w=500',
    'default': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=500'
  },
  'Beauty': {
    'skincare': 'https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=500',
    'makeup': 'https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=500',
    'default': 'https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=500'
  },
  'Books': {
    'default': 'https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=500'
  }
};

export function getProductImage(product: any): string {
  const category = product.category || 'Electronics';
  const name = (product.name || '').toLowerCase();
  
  const categoryImages = imageMap[category] || imageMap['Electronics'];
  
  // Find matching keyword in product name
  for (const [keyword, image] of Object.entries(categoryImages)) {
    if (keyword !== 'default' && name.includes(keyword)) {
      return image;
    }
  }
  
  // Check tags for keywords
  if (product.tags && Array.isArray(product.tags)) {
    for (const tag of product.tags) {
      const tagLower = tag.toLowerCase();
      for (const [keyword, image] of Object.entries(categoryImages)) {
        if (keyword !== 'default' && tagLower.includes(keyword)) {
          return image;
        }
      }
    }
  }
  
  return categoryImages.default;
}
