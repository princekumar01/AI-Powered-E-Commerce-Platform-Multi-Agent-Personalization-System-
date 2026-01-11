import { useState, useEffect } from 'react';
import { VendorSidebar } from './vendor/VendorSidebar';
import { FulfillmentDashboard } from './vendor/FulfillmentDashboard';
import { OrderFulfillmentPage } from './vendor/OrderFulfillmentPage';
import { InventoryManagementPage } from './vendor/InventoryManagementPage';
import { ShippingManagementPage } from './vendor/ShippingManagementPage';
import { ReturnsManagementPage } from './vendor/ReturnsManagementPage';
import { storeManagerApi, ApiOrder, ApiWarehouse, ApiInventoryItem, ApiShipment, ApiReturnRequest } from '../services/storeManagerApi';
import { VendorOrder, Warehouse, InventoryItem, Shipment, ReturnRequest } from '../data/vendorMockData';

interface VendorDashboardProps {
  onLogout: () => void;
}

type VendorPage = 'fulfillment' | 'order-detail' | 'inventory' | 'shipping' | 'returns';

export function VendorDashboard({ onLogout }: VendorDashboardProps) {
  const [currentPage, setCurrentPage] = useState<VendorPage>('fulfillment');
  const [selectedOrder, setSelectedOrder] = useState<VendorOrder | null>(null);
  const [orders, setOrders] = useState<VendorOrder[]>([]);
  const [warehouses, setWarehouses] = useState<Warehouse[]>([]);
  const [inventory, setInventory] = useState<Record<string, InventoryItem[]>>({});
  const [shipments, setShipments] = useState<Shipment[]>([]);
  const [returns, setReturns] = useState<ReturnRequest[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [ordersData, warehousesData, shipmentsData, returnsData] = await Promise.all([
        storeManagerApi.fetchOrders(),
        storeManagerApi.fetchWarehouses(),
        storeManagerApi.fetchShipments(),
        storeManagerApi.fetchReturns()
      ]);

      setOrders(ordersData as VendorOrder[]);
      setWarehouses(warehousesData as Warehouse[]);
      setShipments(shipmentsData as Shipment[]);
      setReturns(returnsData as ReturnRequest[]);

      // Load inventory for each warehouse
      const inventoryData: Record<string, InventoryItem[]> = {};
      for (const warehouse of warehousesData) {
        const warehouseInventory = await storeManagerApi.fetchInventory(warehouse.id);
        inventoryData[warehouse.id] = warehouseInventory as InventoryItem[];
      }
      setInventory(inventoryData);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleNavigate = (page: string) => {
    setCurrentPage(page as VendorPage);
    if (page !== 'order-detail') {
      setSelectedOrder(null);
    }
  };

  const handleViewOrder = async (order: VendorOrder) => {
    setSelectedOrder(order);
    
    // Clear existing warehouses first
    setWarehouses([]);
    
    // Get warehouse recommendation with inventory data
    try {
      console.log('Fetching warehouse recommendation for:', order.customerLocation);
      const recommendation = await storeManagerApi.getWarehouseRecommendation(order, order.customerLocation);
      console.log('Recommendation response:', recommendation);
      
      if (recommendation && recommendation.warehouses) {
        // Update warehouses with real inventory data and mark recommended one
        const recommendedId = recommendation.recommendation?.recommended_warehouse_id;
        console.log('Recommended warehouse ID:', recommendedId);
        
        const updatedWarehouses = recommendation.warehouses.map((w: any) => {
          const inventory: Record<string, number> = {};
          w.inventory.forEach((inv: any) => {
            inventory[inv.sku] = inv.available;
          });
          
          console.log(`Warehouse ${w.id}: distance=${w.distance}, can_fulfill=${w.can_fulfill}, isRecommended=${String(w.id) === recommendedId}`);
          
          return {
            id: String(w.id),
            name: `Warehouse ${w.id} - ${w.location.split(',')[0]}`,
            location: w.location,
            distance: w.distance || (w.priority * 100), // Use calculated distance or fallback
            inventory: inventory,
            isRecommended: String(w.id) === recommendedId
          };
        });
        
        console.log('Updated warehouses:', updatedWarehouses);
        setWarehouses(updatedWarehouses as Warehouse[]);
        
        // Show AI recommendation details
        if (recommendation.recommendation) {
          const rec = recommendation.recommendation;
          console.log(`AI Recommendation: Warehouse ${rec.recommended_warehouse_id} - ${rec.reasoning}`);
        }
      }
    } catch (error) {
      console.error('Failed to get warehouse recommendation:', error);
      // Fallback to default warehouses if API fails
      const fallbackWarehouses = await storeManagerApi.fetchWarehouses();
      setWarehouses(fallbackWarehouses as Warehouse[]);
    }
    
    setCurrentPage('order-detail');
  };

  const handleBackToFulfillment = async () => {
    // Refresh orders data when returning from order detail
    await loadData();
    setCurrentPage('fulfillment');
    setSelectedOrder(null);
  };

  const handleFulfillOrder = async (orderId: string, warehouseId: string) => {
    // Get AI recommendation details
    const order = orders.find(o => o.id === orderId);
    if (order) {
      const recommendation = await storeManagerApi.getWarehouseRecommendation(order, order.customerLocation);
      if (recommendation && recommendation.recommendation) {
        const rec = recommendation.recommendation;
        alert(`AI Recommendation Details:\n\nRecommended Warehouse: ${rec.recommended_warehouse_id}\nReasoning: ${rec.reasoning}\nEstimated Delivery: ${rec.estimated_delivery_days} days\nConfidence: ${(rec.confidence_score * 100).toFixed(1)}%\n\nOrder ${orderId} will be assigned to warehouse ${warehouseId}`);
      }
    }
    // Refresh orders data after fulfillment
    await loadData();
    handleBackToFulfillment();
  };

  const handleRejectOrder = (orderId: string) => {
    alert(`Order ${orderId} rejected due to insufficient inventory.\nThis would call API: POST /api/orders/${orderId}/reject`);
    // Refresh orders data after rejection
    loadData();
    handleBackToFulfillment();
  };

  const handleApproveReturn = async (returnId: string) => {
    const success = await storeManagerApi.approveReturn(returnId);
    if (success) {
      alert(`Return ${returnId} approved successfully!`);
      // Refresh returns data
      const returnsData = await storeManagerApi.fetchReturns();
      setReturns(returnsData as ReturnRequest[]);
    } else {
      alert(`Failed to approve return ${returnId}`);
    }
  };

  const handleRejectReturn = async (returnId: string) => {
    const success = await storeManagerApi.rejectReturn(returnId);
    if (success) {
      alert(`Return ${returnId} rejected successfully!`);
      // Refresh returns data
      const returnsData = await storeManagerApi.fetchReturns();
      setReturns(returnsData as ReturnRequest[]);
    } else {
      alert(`Failed to reject return ${returnId}`);
    }
  };

  const renderPage = () => {
    if (loading) {
      return (
        <div className="flex items-center justify-center h-64">
          <div className="text-lg text-gray-600">Loading real data from database...</div>
        </div>
      );
    }

    switch (currentPage) {
      case 'fulfillment':
        return (
          <FulfillmentDashboard
            orders={orders}
            onViewOrder={handleViewOrder}
          />
        );

      case 'order-detail':
        if (!selectedOrder) {
          setCurrentPage('fulfillment');
          return null;
        }
        return (
          <OrderFulfillmentPage
            order={selectedOrder}
            warehouses={warehouses.length > 0 ? warehouses : []} // Use updated warehouses or empty array
            onBack={handleBackToFulfillment}
            onFulfillOrder={handleFulfillOrder}
            onRejectOrder={handleRejectOrder}
          />
        );

      case 'inventory':
        return (
          <InventoryManagementPage
            warehouses={Object.keys(inventory)}
            inventoryData={inventory}
          />
        );

      case 'shipping':
        return <ShippingManagementPage shipments={shipments} />;

      case 'returns':
        return (
          <ReturnsManagementPage
            returnRequests={returns}
            onApproveReturn={handleApproveReturn}
            onRejectReturn={handleRejectReturn}
          />
        );

      default:
        return null;
    }
  };

  return (
    <div className="flex min-h-screen bg-gray-100">
      <VendorSidebar
        currentPage={currentPage}
        onNavigate={handleNavigate}
        onLogout={onLogout}
      />
      <div className="flex-1 overflow-auto">
        {renderPage()}
      </div>
    </div>
  );
}
