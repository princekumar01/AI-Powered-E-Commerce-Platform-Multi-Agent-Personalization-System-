export interface Product {
  id: number;
  name: string;
  category: string;
  price: number;
  description: string;
  image: string;
  features: string[];
  brand?: string;
  inStock: boolean;
  rating: number;
  reviews: Review[];
  discount?: number;
  originalPrice?: number;
  colors?: string[];
  sizes?: string[];
  stockQuantity: number;
}

export interface Review {
  id: number;
  userName: string;
  rating: number;
  comment: string;
  date: string;
}

export interface CartItem {
  product: Product;
  quantity: number;
  selectedColor?: string;
  selectedSize?: string;
}

export interface UserProfile {
  name: string;
  email: string;
  phone: string;
  addresses: Address[];
}

export interface Address {
  id: number;
  type: string;
  street: string;
  city: string;
  state: string;
  zipCode: string;
  isDefault: boolean;
}

export interface Order {
  id: number;
  date: string;
  total: number;
  status: string;
  items: CartItem[];
  returnStatus?: string;
  returnReason?: string;
  pickupDate?: string;
}
