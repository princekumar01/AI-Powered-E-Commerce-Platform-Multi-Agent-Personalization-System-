import { Product, UserProfile, Order } from '../types/product';

export const mockProducts: Product[] = [
  // Electronics
  {
    id: 1,
    name: 'Wireless Headphones Pro',
    category: 'Electronics',
    price: 299.99,
    originalPrice: 399.99,
    discount: 25,
    description: 'Premium wireless headphones with active noise cancellation and superior sound quality. Experience crystal-clear audio and all-day comfort.',
    image: 'https://images.unsplash.com/photo-1713618651165-a3cf7f85506c?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxtb2Rlcm4lMjBoZWFkcGhvbmVzfGVufDF8fHx8MTc2NjQ5NzE2Mnww&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['Active Noise Cancellation', '40-hour battery life', 'Premium leather cushions', 'Bluetooth 5.0', 'Foldable design'],
    brand: 'AudioTech',
    inStock: true,
    stockQuantity: 45,
    rating: 4.5,
    colors: ['Black', 'Silver', 'Blue'],
    reviews: [
      { id: 1, userName: 'John Doe', rating: 5, comment: 'Amazing sound quality! Best headphones I\'ve ever owned.', date: '2024-12-15' },
      { id: 2, userName: 'Sarah Smith', rating: 4, comment: 'Great product, but a bit pricey. Worth it for the quality.', date: '2024-12-10' },
      { id: 3, userName: 'Mike Johnson', rating: 5, comment: 'Noise cancellation is fantastic. Perfect for travel.', date: '2024-12-05' }
    ],
  },
  {
    id: 2,
    name: 'Mechanical Keyboard RGB',
    category: 'Electronics',
    price: 149.99,
    description: 'Full-size mechanical keyboard with customizable RGB lighting and premium switches. Perfect for gamers and professionals.',
    image: 'https://images.unsplash.com/photo-1694405156884-dea1ffb40ede?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHx3aXJlbGVzcyUyMGtleWJvYXJkfGVufDF8fHx8MTc2NjQ3NjIwNnww&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['Cherry MX switches', 'Per-key RGB lighting', 'USB-C connection', 'Aluminum frame', 'Programmable keys'],
    brand: 'KeyMaster',
    inStock: true,
    stockQuantity: 32,
    rating: 4.7,
    reviews: [
      { id: 4, userName: 'Gamer123', rating: 5, comment: 'Best keyboard for gaming! Super responsive.', date: '2024-12-18' },
      { id: 5, userName: 'Alex Brown', rating: 4, comment: 'Love the RGB lighting. Keys feel great.', date: '2024-12-12' }
    ],
  },
  {
    id: 3,
    name: 'Smartphone Ultra 5G',
    category: 'Electronics',
    price: 999.99,
    originalPrice: 1199.99,
    discount: 17,
    description: 'Latest flagship smartphone with 5G connectivity and cutting-edge camera technology. Capture stunning photos and videos.',
    image: 'https://images.unsplash.com/photo-1732998369893-af4c9a4695fe?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxzbWFydHBob25lJTIwZGV2aWNlfGVufDF8fHx8MTc2NjQwNzI4Nnww&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['6.7" OLED display', '108MP triple camera', '5000mAh battery', '12GB RAM', '256GB storage'],
    brand: 'TechPhone',
    inStock: true,
    stockQuantity: 28,
    rating: 4.8,
    colors: ['Black', 'White', 'Blue', 'Pink'],
    reviews: [
      { id: 6, userName: 'Emily Davis', rating: 5, comment: 'Camera quality is incredible! Love this phone.', date: '2024-12-20' },
      { id: 7, userName: 'Chris Wilson', rating: 5, comment: 'Fast, smooth, and beautiful design.', date: '2024-12-16' }
    ],
  },
  {
    id: 4,
    name: 'Laptop Pro 15"',
    category: 'Electronics',
    price: 1799.99,
    description: 'High-performance laptop for professionals with stunning display and powerful processor. Perfect for creative work and productivity.',
    image: 'https://images.unsplash.com/photo-1511385348-a52b4a160dc2?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxsYXB0b3AlMjBjb21wdXRlcnxlbnwxfHx8fDE3NjY0MTQyODZ8MA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['Intel i7 processor', '16GB RAM', '512GB SSD', '15.6" 4K display', 'Backlit keyboard'],
    brand: 'CompuMax',
    inStock: true,
    stockQuantity: 15,
    rating: 4.6,
    reviews: [
      { id: 8, userName: 'Designer Pro', rating: 5, comment: 'Perfect for video editing and design work.', date: '2024-12-14' }
    ],
  },
  {
    id: 5,
    name: 'Smart Watch Elite',
    category: 'Trending',
    price: 399.99,
    originalPrice: 499.99,
    discount: 20,
    description: 'Advanced smartwatch with health tracking, GPS, and long battery life. Stay connected and healthy.',
    image: 'https://images.unsplash.com/photo-1579586337278-3befd40fd17a?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxzbWFydCUyMHdhdGNofGVufDF8fHx8MTc2NjQ3NzY4NHww&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['Heart rate monitor', 'GPS tracking', 'Water resistant', '7-day battery', 'Sleep tracking'],
    brand: 'WristTech',
    inStock: true,
    stockQuantity: 67,
    rating: 4.4,
    colors: ['Black', 'Silver', 'Gold', 'Rose Gold'],
    sizes: ['Small', 'Medium', 'Large'],
    reviews: [
      { id: 9, userName: 'Fitness Fan', rating: 4, comment: 'Great for tracking workouts. Battery life is excellent.', date: '2024-12-19' }
    ],
  },
  {
    id: 6,
    name: 'Wireless Mouse Pro',
    category: 'Electronics',
    price: 79.99,
    originalPrice: 99.99,
    discount: 20,
    description: 'Ergonomic wireless mouse with precision tracking and customizable buttons. Comfortable for all-day use.',
    image: 'https://images.unsplash.com/photo-1660491083562-d91a64d6ea9c?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHx3aXJlbGVzcyUyMG1vdXNlfGVufDF8fHx8MTc2NjQ2NTg1N3ww&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['16000 DPI sensor', '6 programmable buttons', '70-hour battery', 'Ergonomic design', 'RGB lighting'],
    brand: 'ClickMaster',
    inStock: true,
    stockQuantity: 89,
    rating: 4.3,
    colors: ['Black', 'White'],
    reviews: [
      { id: 10, userName: 'Office Worker', rating: 4, comment: 'Very comfortable for long hours of work.', date: '2024-12-11' }
    ],
  },
  {
    id: 7,
    name: 'Tablet Plus 12"',
    category: 'Electronics',
    price: 799.99,
    description: 'Versatile tablet with stunning display, perfect for work and entertainment. Powerful and portable.',
    image: 'https://images.unsplash.com/photo-1714071803623-9594e3b77862?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHx0YWJsZXQlMjBkZXZpY2V8ZW58MXx8fHwxNzY2NDE3Mzg5fDA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['12.9" Retina display', '256GB storage', 'Stylus support', 'All-day battery', 'Front and rear cameras'],
    brand: 'TabletCo',
    inStock: true,
    stockQuantity: 41,
    rating: 4.7,
    reviews: [
      { id: 11, userName: 'Artist', rating: 5, comment: 'Perfect for digital art. Screen is beautiful.', date: '2024-12-17' }
    ],
  },
  {
    id: 8,
    name: 'DSLR Camera Pro',
    category: 'Electronics',
    price: 1499.99,
    description: 'Professional DSLR camera with high-resolution sensor and advanced features. Capture memories in stunning detail.',
    image: 'https://images.unsplash.com/photo-1579535984712-92fffbbaa266?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxjYW1lcmElMjBwaG90b2dyYXBoeXxlbnwxfHx8fDE3NjY0OTQxNDR8MA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['24MP sensor', '4K video recording', 'Wi-Fi & Bluetooth', 'Dual card slots', 'Weather sealed'],
    brand: 'PhotoPro',
    inStock: true,
    stockQuantity: 19,
    rating: 4.9,
    reviews: [
      { id: 12, userName: 'Photographer', rating: 5, comment: 'Professional quality. Worth every penny.', date: '2024-12-13' }
    ],
  },
  {
    id: 9,
    name: 'Wireless Earbuds Pro',
    category: 'Best Offers',
    price: 199.99,
    originalPrice: 279.99,
    discount: 29,
    description: 'Premium wireless earbuds with superior sound quality and active noise cancellation. Compact and powerful.',
    image: 'https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHx3aXJlbGVzcyUyMGVhcmJ1ZHN8ZW58MXx8fHwxNzY2NDY4ODA1fDA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['Active Noise Cancellation', '24-hour battery with case', 'Wireless charging', 'IPX4 water resistant', 'Touch controls'],
    brand: 'AudioTech',
    inStock: true,
    stockQuantity: 156,
    rating: 4.6,
    colors: ['Black', 'White', 'Blue'],
    reviews: [
      { id: 13, userName: 'Music Lover', rating: 5, comment: 'Sound quality is amazing for the price!', date: '2024-12-21' },
      { id: 14, userName: 'Runner', rating: 4, comment: 'Great for workouts. Stay in place well.', date: '2024-12-19' }
    ],
  },
  {
    id: 10,
    name: 'Gaming Console X',
    category: 'Trending',
    price: 499.99,
    description: 'Next-gen gaming console with 4K gaming and ultra-fast loading times. Experience gaming like never before.',
    image: 'https://images.unsplash.com/photo-1604846887565-640d2f52d564?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxnYW1pbmclMjBjb25zb2xlfGVufDF8fHx8MTc2NjQ1NTk5N3ww&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['4K gaming at 120fps', 'Custom SSD', 'Ray tracing support', 'Backward compatible', '1TB storage'],
    brand: 'GameTech',
    inStock: true,
    stockQuantity: 24,
    rating: 4.8,
    reviews: [
      { id: 15, userName: 'Gamer Pro', rating: 5, comment: 'Graphics are insane! Loading times are super fast.', date: '2024-12-22' }
    ],
  },
  {
    id: 11,
    name: 'Smart Speaker AI',
    category: 'Trending',
    price: 129.99,
    originalPrice: 159.99,
    discount: 19,
    description: 'Intelligent smart speaker with voice assistant and premium sound. Control your smart home with ease.',
    image: 'https://images.unsplash.com/photo-1586078875290-c22eb791ad5d?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxzbWFydCUyMHNwZWFrZXJ8ZW58MXx8fHwxNzY2NDUyMTA2fDA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['360-degree sound', 'Voice assistant', 'Smart home control', 'Multi-room audio', 'Touch controls'],
    brand: 'SmartHome',
    inStock: true,
    stockQuantity: 73,
    rating: 4.5,
    colors: ['Black', 'White', 'Grey'],
    reviews: [
      { id: 16, userName: 'Tech Enthusiast', rating: 4, comment: 'Great sound and voice recognition works well.', date: '2024-12-18' }
    ],
  },
  {
    id: 12,
    name: 'Fitness Tracker Band',
    category: 'Best Offers',
    price: 79.99,
    originalPrice: 119.99,
    discount: 33,
    description: 'Affordable fitness tracker with heart rate monitoring and sleep tracking. Stay motivated and healthy.',
    image: 'https://images.unsplash.com/photo-1434494878577-86c23bcb06b9?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxmaXRuZXNzJTIwdHJhY2tlcnxlbnwxfHx8fDE3NjYzODg3MDJ8MA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['Heart rate monitor', 'Sleep tracking', 'Step counter', '10-day battery', 'Water resistant'],
    brand: 'FitTrack',
    inStock: true,
    stockQuantity: 203,
    rating: 4.2,
    sizes: ['Small', 'Medium', 'Large'],
    reviews: [
      { id: 17, userName: 'Health Guru', rating: 4, comment: 'Good value for money. Tracks everything I need.', date: '2024-12-20' }
    ],
  },
  // Fashion
  {
    id: 13,
    name: 'Designer Leather Jacket',
    category: 'Fashion',
    price: 249.99,
    originalPrice: 349.99,
    discount: 29,
    description: 'Premium leather jacket with modern design. Perfect for any season and occasion.',
    image: 'https://images.unsplash.com/photo-1641839227948-0a1033b7e85e?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxmYXNoaW9uJTIwY2xvdGhpbmclMjBzdHlsZXxlbnwxfHx8fDE3NjY1NTUyODF8MA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['100% genuine leather', 'Multiple pockets', 'Comfortable fit', 'Available in multiple sizes', 'Easy care'],
    brand: 'StyleCo',
    inStock: true,
    stockQuantity: 28,
    rating: 4.6,
    sizes: ['S', 'M', 'L', 'XL'],
    colors: ['Black', 'Brown', 'Navy'],
    reviews: [
      { id: 18, userName: 'Fashion Lover', rating: 5, comment: 'Love this jacket! Fits perfectly and looks amazing.', date: '2024-12-22' },
      { id: 19, userName: 'Style Maven', rating: 4, comment: 'Great quality leather. A bit stiff at first but breaks in nicely.', date: '2024-12-18' }
    ],
  },
  // Home & Kitchen
  {
    id: 14,
    name: 'Smart Coffee Maker',
    category: 'Home & Kitchen',
    price: 159.99,
    description: 'WiFi-enabled coffee maker with programmable settings and app control. Wake up to fresh coffee every morning.',
    image: 'https://images.unsplash.com/photo-1586208958839-06c17cacdf08?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxraXRjaGVuJTIwYXBwbGlhbmNlc3xlbnwxfHx8fDE3NjY1NTI0NTd8MA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['App control', '12-cup capacity', 'Programmable timer', 'Auto shut-off', 'Thermal carafe'],
    brand: 'BrewMaster',
    inStock: true,
    stockQuantity: 56,
    rating: 4.5,
    reviews: [
      { id: 20, userName: 'Coffee Addict', rating: 5, comment: 'Life changing! Love waking up to fresh coffee.', date: '2024-12-21' },
      { id: 21, userName: 'Morning Person', rating: 4, comment: 'Great coffee maker. App is very user friendly.', date: '2024-12-17' }
    ],
  },
  // Sports
  {
    id: 15,
    name: 'Yoga Mat Premium',
    category: 'Sports',
    price: 49.99,
    originalPrice: 69.99,
    discount: 29,
    description: 'Extra thick yoga mat with excellent grip and cushioning. Perfect for yoga, pilates, and general fitness.',
    image: 'https://images.unsplash.com/photo-1602211844066-d3bb556e983b?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxzcG9ydHMlMjBlcXVpcG1lbnR8ZW58MXx8fHwxNzY2NTQzMTEwfDA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['6mm thickness', 'Non-slip surface', 'Eco-friendly material', 'Includes carrying strap', 'Easy to clean'],
    brand: 'FitPro',
    inStock: true,
    stockQuantity: 89,
    rating: 4.7,
    colors: ['Purple', 'Blue', 'Green', 'Pink'],
    reviews: [
      { id: 22, userName: 'Yoga Enthusiast', rating: 5, comment: 'Best yoga mat I\'ve used! Great cushioning.', date: '2024-12-19' }
    ],
  },
  // Beauty
  {
    id: 16,
    name: 'Skincare Gift Set',
    category: 'Beauty',
    price: 89.99,
    originalPrice: 129.99,
    discount: 31,
    description: 'Complete skincare routine with cleanser, toner, serum, and moisturizer. All natural ingredients for glowing skin.',
    image: 'https://images.unsplash.com/photo-1598528738936-c50861cc75a9?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxiZWF1dHklMjBwcm9kdWN0c3xlbnwxfHx8fDE3NjY0ODY0NTJ8MA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['4-step routine', 'Natural ingredients', 'Suitable for all skin types', 'Dermatologist tested', 'Cruelty-free'],
    brand: 'GlowSkin',
    inStock: true,
    stockQuantity: 73,
    rating: 4.8,
    reviews: [
      { id: 23, userName: 'Beauty Queen', rating: 5, comment: 'My skin has never looked better! Highly recommend.', date: '2024-12-23' },
      { id: 24, userName: 'Skincare Lover', rating: 5, comment: 'Love the natural ingredients. No irritation at all.', date: '2024-12-20' }
    ],
  },
  // Books
  {
    id: 17,
    name: 'Bestseller Fiction Collection',
    category: 'Books',
    price: 39.99,
    description: 'Collection of 3 bestselling fiction novels. Perfect for book lovers and gift giving.',
    image: 'https://images.unsplash.com/photo-1506880018603-83d5b814b5a6?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxib29rcyUyMHJlYWRpbmd8ZW58MXx8fHwxNzY2NDM3NjYwfDA&ixlib=rb-4.1.0&q=80&w=1080',
    features: ['3 bestselling titles', 'Hardcover editions', 'Multiple genres', 'Perfect gift set', 'Award-winning authors'],
    brand: 'BookHub',
    inStock: true,
    stockQuantity: 145,
    rating: 4.9,
    reviews: [
      { id: 25, userName: 'Book Worm', rating: 5, comment: 'Great selection of books! Couldn\'t put them down.', date: '2024-12-22' }
    ],
  },
];

export const mockUserProfile: UserProfile = {
  name: 'John Doe',
  email: 'john.doe@example.com',
  phone: '+1 (555) 123-4567',
  addresses: [
    {
      id: 1,
      type: 'Home',
      street: '123 Main Street',
      city: 'New York',
      state: 'NY',
      zipCode: '10001',
      isDefault: true,
    },
    {
      id: 2,
      type: 'Work',
      street: '456 Business Ave',
      city: 'New York',
      state: 'NY',
      zipCode: '10002',
      isDefault: false,
    },
  ],
};

export const mockOrders: Order[] = [
  {
    id: 1001,
    date: '2024-12-15',
    total: 599.98,
    status: 'Delivered',
    items: [
      {
        product: mockProducts[0],
        quantity: 2,
        selectedColor: 'Black',
      },
    ],
  },
  {
    id: 1002,
    date: '2024-12-10',
    total: 1799.99,
    status: 'Shipped',
    items: [
      {
        product: mockProducts[3],
        quantity: 1,
      },
    ],
  },
  {
    id: 1003,
    date: '2024-12-05',
    total: 399.98,
    status: 'Processing',
    items: [
      {
        product: mockProducts[8],
        quantity: 2,
        selectedColor: 'White',
      },
    ],
  },
];
