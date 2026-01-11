export interface VendorOrder {
  id: string;
  customerLocation: string;
  status: 'New' | 'Fulfilled' | 'Shipped' | 'Returned';
  createdDate: string;
  items: Array<{
    sku: string;
    name: string;
    quantity: number;
  }>;
  deliveryLocation: {
    address: string;
    city: string;
    state: string;
    zip: string;
  };
}

export interface Warehouse {
  id: string;
  name: string;
  location: string;
  distance: number;
  inventory: Record<string, number>;
  isRecommended?: boolean;
}

export interface InventoryItem {
  sku: string;
  productName: string;
  availableQuantity: number;
  reservedQuantity: number;
  lowStockThreshold: number;
}

export interface Shipment {
  id: string;
  orderId: string;
  warehouse: string;
  status: 'Packed' | 'Shipped' | 'Delivered';
  createdDate: string;
  estimatedDelivery: string;
}

export interface ReturnRequest {
  id: string;
  orderId: string;
  reason: string;
  status: 'Pending' | 'Approved' | 'Rejected';
  createdDate: string;
  items: Array<{
    sku: string;
    name: string;
    quantity: number;
  }>;
}

export const mockVendorOrders: VendorOrder[] = [
  {
    id: 'ORD-2024-001',
    customerLocation: 'New York, NY',
    status: 'New',
    createdDate: '2024-12-30',
    items: [
      { sku: 'SKU-1001', name: 'Wireless Headphones', quantity: 2 },
      { sku: 'SKU-1002', name: 'Phone Case', quantity: 1 },
    ],
    deliveryLocation: {
      address: '123 Main Street',
      city: 'New York',
      state: 'NY',
      zip: '10001',
    },
  },
  {
    id: 'ORD-2024-002',
    customerLocation: 'Los Angeles, CA',
    status: 'Fulfilled',
    createdDate: '2024-12-29',
    items: [
      { sku: 'SKU-2001', name: 'Smart Watch', quantity: 1 },
    ],
    deliveryLocation: {
      address: '456 Oak Avenue',
      city: 'Los Angeles',
      state: 'CA',
      zip: '90001',
    },
  },
  {
    id: 'ORD-2024-003',
    customerLocation: 'Chicago, IL',
    status: 'Shipped',
    createdDate: '2024-12-28',
    items: [
      { sku: 'SKU-3001', name: 'Laptop Stand', quantity: 1 },
      { sku: 'SKU-3002', name: 'USB Cable', quantity: 3 },
    ],
    deliveryLocation: {
      address: '789 Pine Road',
      city: 'Chicago',
      state: 'IL',
      zip: '60007',
    },
  },
  {
    id: 'ORD-2024-004',
    customerLocation: 'Houston, TX',
    status: 'New',
    createdDate: '2024-12-30',
    items: [
      { sku: 'SKU-4001', name: 'Bluetooth Speaker', quantity: 1 },
    ],
    deliveryLocation: {
      address: '321 Cedar Lane',
      city: 'Houston',
      state: 'TX',
      zip: '77001',
    },
  },
  {
    id: 'ORD-2024-005',
    customerLocation: 'Miami, FL',
    status: 'Returned',
    createdDate: '2024-12-25',
    items: [
      { sku: 'SKU-5001', name: 'Tablet', quantity: 1 },
    ],
    deliveryLocation: {
      address: '555 Beach Drive',
      city: 'Miami',
      state: 'FL',
      zip: '33101',
    },
  },
];

export const mockWarehouses: Warehouse[] = [
  {
    id: 'WH-EAST-01',
    name: 'East Coast Warehouse',
    location: 'Newark, NJ',
    distance: 15,
    isRecommended: true,
    inventory: {
      'SKU-1001': 150,
      'SKU-1002': 300,
      'SKU-2001': 45,
      'SKU-3001': 80,
      'SKU-3002': 500,
    },
  },
  {
    id: 'WH-WEST-01',
    name: 'West Coast Warehouse',
    location: 'Los Angeles, CA',
    distance: 2800,
    inventory: {
      'SKU-1001': 200,
      'SKU-1002': 150,
      'SKU-2001': 60,
      'SKU-4001': 120,
    },
  },
  {
    id: 'WH-CENTRAL-01',
    name: 'Central Warehouse',
    location: 'Dallas, TX',
    distance: 1400,
    inventory: {
      'SKU-1001': 100,
      'SKU-2001': 30,
      'SKU-3001': 45,
      'SKU-3002': 200,
      'SKU-4001': 90,
    },
  },
  {
    id: 'WH-SOUTH-01',
    name: 'Southern Warehouse',
    location: 'Atlanta, GA',
    distance: 850,
    inventory: {
      'SKU-1001': 75,
      'SKU-1002': 180,
      'SKU-5001': 25,
    },
  },
];

export const mockInventory: Record<string, InventoryItem[]> = {
  'WH-EAST-01': [
    {
      sku: 'SKU-1001',
      productName: 'Wireless Headphones',
      availableQuantity: 150,
      reservedQuantity: 25,
      lowStockThreshold: 50,
    },
    {
      sku: 'SKU-1002',
      productName: 'Phone Case',
      availableQuantity: 300,
      reservedQuantity: 15,
      lowStockThreshold: 100,
    },
    {
      sku: 'SKU-2001',
      productName: 'Smart Watch',
      availableQuantity: 45,
      reservedQuantity: 10,
      lowStockThreshold: 50,
    },
    {
      sku: 'SKU-3001',
      productName: 'Laptop Stand',
      availableQuantity: 80,
      reservedQuantity: 5,
      lowStockThreshold: 30,
    },
    {
      sku: 'SKU-3002',
      productName: 'USB Cable',
      availableQuantity: 500,
      reservedQuantity: 50,
      lowStockThreshold: 200,
    },
  ],
  'WH-WEST-01': [
    {
      sku: 'SKU-1001',
      productName: 'Wireless Headphones',
      availableQuantity: 200,
      reservedQuantity: 30,
      lowStockThreshold: 50,
    },
    {
      sku: 'SKU-1002',
      productName: 'Phone Case',
      availableQuantity: 150,
      reservedQuantity: 20,
      lowStockThreshold: 100,
    },
    {
      sku: 'SKU-2001',
      productName: 'Smart Watch',
      availableQuantity: 60,
      reservedQuantity: 8,
      lowStockThreshold: 50,
    },
    {
      sku: 'SKU-4001',
      productName: 'Bluetooth Speaker',
      availableQuantity: 120,
      reservedQuantity: 15,
      lowStockThreshold: 40,
    },
  ],
};

export const mockShipments: Shipment[] = [
  {
    id: 'SHIP-2024-001',
    orderId: 'ORD-2024-002',
    warehouse: 'WH-WEST-01',
    status: 'Shipped',
    createdDate: '2024-12-29',
    estimatedDelivery: '2024-12-31',
  },
  {
    id: 'SHIP-2024-002',
    orderId: 'ORD-2024-003',
    warehouse: 'WH-CENTRAL-01',
    status: 'Delivered',
    createdDate: '2024-12-28',
    estimatedDelivery: '2024-12-30',
  },
  {
    id: 'SHIP-2024-003',
    orderId: 'ORD-2024-006',
    warehouse: 'WH-EAST-01',
    status: 'Packed',
    createdDate: '2024-12-30',
    estimatedDelivery: '2025-01-02',
  },
];

export const mockReturnRequests: ReturnRequest[] = [
  {
    id: 'RET-2024-001',
    orderId: 'ORD-2024-005',
    reason: 'Product defective',
    status: 'Pending',
    createdDate: '2024-12-28',
    items: [
      { sku: 'SKU-5001', name: 'Tablet', quantity: 1 },
    ],
  },
  {
    id: 'RET-2024-002',
    orderId: 'ORD-2024-010',
    reason: 'Wrong item received',
    status: 'Approved',
    createdDate: '2024-12-27',
    items: [
      { sku: 'SKU-1001', name: 'Wireless Headphones', quantity: 1 },
    ],
  },
  {
    id: 'RET-2024-003',
    orderId: 'ORD-2024-015',
    reason: 'Customer changed mind',
    status: 'Rejected',
    createdDate: '2024-12-26',
    items: [
      { sku: 'SKU-2001', name: 'Smart Watch', quantity: 1 },
    ],
  },
];
