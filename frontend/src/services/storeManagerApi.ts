const API_BASE_URL = 'http://127.0.0.1:8000';

export interface ApiOrder {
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

export interface ApiInventoryItem {
  sku: string;
  productName: string;
  availableQuantity: number;
  reservedQuantity: number;
  lowStockThreshold: number;
}

export interface ApiWarehouse {
  id: string;
  name: string;
  location: string;
  distance: number;
  inventory: Record<string, number>;
  isRecommended?: boolean;
}

export interface ApiShipment {
  id: string;
  orderId: string;
  warehouse: string;
  status: 'Packed' | 'Shipped' | 'Delivered';
  createdDate: string;
  estimatedDelivery: string;
}

export interface ApiReturnRequest {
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

class StoreManagerApi {
  async fetchOrders(): Promise<ApiOrder[]> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/orders`);
      const data = await response.json();
      return data.success ? data.orders : [];
    } catch (error) {
      console.error('Failed to fetch orders:', error);
      return [];
    }
  }

  async fetchInventory(warehouseId: string): Promise<ApiInventoryItem[]> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/inventory/${warehouseId}`);
      const data = await response.json();
      return data.success ? data.inventory : [];
    } catch (error) {
      console.error('Failed to fetch inventory:', error);
      return [];
    }
  }

  async fetchWarehouses(): Promise<ApiWarehouse[]> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/warehouses`);
      const data = await response.json();
      return data.success ? data.warehouses : [];
    } catch (error) {
      console.error('Failed to fetch warehouses:', error);
      return [];
    }
  }

  async fetchShipments(): Promise<ApiShipment[]> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/shipments`);
      const data = await response.json();
      return data.success ? data.shipments : [];
    } catch (error) {
      console.error('Failed to fetch shipments:', error);
      return [];
    }
  }

  async fetchReturns(): Promise<ApiReturnRequest[]> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/returns`);
      const data = await response.json();
      return data.success ? data.returns : [];
    } catch (error) {
      console.error('Failed to fetch returns:', error);
      return [];
    }
  }

  async getWarehouseRecommendation(order: any, customerLocation: string): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/warehouse-recommendation`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ order, customerLocation })
      });
      const data = await response.json();
      console.log('Warehouse recommendation response:', data);
      return data.success ? data : null;
    } catch (error) {
      console.error('Failed to get warehouse recommendation:', error);
      return null;
    }
  }

  async approveReturn(returnId: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/returns/${returnId}/approve`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await response.json();
      return data.success;
    } catch (error) {
      console.error('Failed to approve return:', error);
      return false;
    }
  }

  async rejectReturn(returnId: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/returns/${returnId}/reject`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await response.json();
      return data.success;
    } catch (error) {
      console.error('Failed to reject return:', error);
      return false;
    }
  }

  async fulfillOrder(orderId: string, warehouseId: string, reasoning: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/orders/${orderId}/fulfill`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ warehouse_id: warehouseId, reasoning })
      });
      const data = await response.json();
      return data.success;
    } catch (error) {
      console.error('Failed to fulfill order:', error);
      return false;
    }
  }

  async rejectOrder(orderId: string, reason: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/orders/${orderId}/reject`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason })
      });
      const data = await response.json();
      return data.success;
    } catch (error) {
      console.error('Failed to reject order:', error);
      return false;
    }
  }

  async getFulfillmentDetails(orderId: string): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/orders/${orderId}/fulfillment`);
      const data = await response.json();
      return data.success ? data.fulfillment : null;
    } catch (error) {
      console.error('Failed to get fulfillment details:', error);
      return null;
    }
  }

  async getShippingDetails(orderId: string): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/orders/${orderId}/shipping`);
      const data = await response.json();
      return data.success ? data.shipping : null;
    } catch (error) {
      console.error('Failed to get shipping details:', error);
      return null;
    }
  }

  async shipOrder(orderId: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/orders/${orderId}/ship`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await response.json();
      return data.success;
    } catch (error) {
      console.error('Failed to ship order:', error);
      return false;
    }
  }

  async getReturnDetails(orderId: string): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/orders/${orderId}/return-details`);
      const data = await response.json();
      return data.success ? data.return_details : null;
    } catch (error) {
      console.error('Failed to get return details:', error);
      return null;
    }
  }

  async deliverOrder(orderId: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/orders/${orderId}/deliver`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await response.json();
      return data.success;
    } catch (error) {
      console.error('Failed to deliver order:', error);
      return false;
    }
  }
  async finalApproveReturn(orderId: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/returns/${orderId}/final-approve`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await response.json();
      return data.success;
    } catch (error) {
      console.error('Failed to finally approve return:', error);
      return false;
    }
  }

  async finalRejectReturn(orderId: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/store-manager/returns/${orderId}/final-reject`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await response.json();
      return data.success;
    } catch (error) {
      console.error('Failed to finally reject return:', error);
      return false;
    }
  }
}

export const storeManagerApi = new StoreManagerApi();
