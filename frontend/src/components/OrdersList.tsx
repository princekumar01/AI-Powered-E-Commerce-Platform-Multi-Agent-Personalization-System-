import { Package, ChevronRight } from 'lucide-react';
import { Badge } from './ui/badge';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from './ui/table';

interface Order {
  id: string;
  customerId: string;
  customerName: string;
  status: 'processing' | 'address_updated' | 'shipped';
  totalAmount: number;
  timestamp: string;
  addressChanged: boolean;
}

const mockOrders: Order[] = [
  {
    id: 'ORD-2024-8821',
    customerId: 'CUST-4521',
    customerName: 'John Smith',
    status: 'address_updated',
    totalAmount: 299.97,
    timestamp: '2024-12-30 14:25:10',
    addressChanged: true,
  },
  {
    id: 'ORD-2024-8822',
    customerId: 'CUST-7832',
    customerName: 'Mary Davis',
    status: 'processing',
    totalAmount: 1299.00,
    timestamp: '2024-12-30 14:23:45',
    addressChanged: false,
  },
  {
    id: 'ORD-2024-8823',
    customerId: 'CUST-2109',
    customerName: 'Alex Kumar',
    status: 'shipped',
    totalAmount: 542.35,
    timestamp: '2024-12-30 14:20:22',
    addressChanged: false,
  },
];

interface OrdersListProps {
  onSelectOrder: (orderId: string) => void;
}

export function OrdersList({ onSelectOrder }: OrdersListProps) {
  return (
    <div>
      {/* Header */}
      <header className="bg-white border-b border-border">
        <div className="px-8 py-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
              <Package className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <h1 className="text-foreground">Transaction Module</h1>
              <p className="text-muted-foreground mt-0.5 text-sm">
                Order processing and delivery management
              </p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="px-8 py-6">
        <div className="bg-white rounded-lg border border-border">
          <div className="px-6 py-4 border-b border-border">
            <h2 className="text-foreground">Active Orders</h2>
            <p className="text-muted-foreground mt-1 text-sm">
              Click on an order to view details and delivery information
            </p>
          </div>

          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Order ID</TableHead>
                  <TableHead>Customer</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Amount</TableHead>
                  <TableHead>Timestamp</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {mockOrders.map((order) => (
                  <TableRow 
                    key={order.id} 
                    className="hover:bg-muted/30 cursor-pointer"
                    onClick={() => onSelectOrder(order.id)}
                  >
                    <TableCell>
                      <span className="text-foreground">{order.id}</span>
                    </TableCell>
                    <TableCell>
                      <div>
                        <div className="text-foreground">{order.customerName}</div>
                        <div className="text-muted-foreground text-xs mt-0.5">
                          {order.customerId}
                        </div>
                      </div>
                    </TableCell>
                    <TableCell>
                      {order.status === 'address_updated' && (
                        <Badge className="bg-amber-50 text-amber-700 border-amber-200 hover:bg-amber-50">
                          Address Updated
                        </Badge>
                      )}
                      {order.status === 'processing' && (
                        <Badge className="bg-blue-50 text-blue-700 border-blue-200 hover:bg-blue-50">
                          Processing
                        </Badge>
                      )}
                      {order.status === 'shipped' && (
                        <Badge className="bg-green-50 text-green-700 border-green-200 hover:bg-green-50">
                          Shipped
                        </Badge>
                      )}
                    </TableCell>
                    <TableCell>
                      <span className="text-foreground">${order.totalAmount.toFixed(2)}</span>
                    </TableCell>
                    <TableCell>
                      <span className="text-muted-foreground text-sm">{order.timestamp}</span>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center justify-end">
                        <button
                          className="p-1.5 hover:bg-blue-50 rounded transition-colors"
                          title="View Details"
                        >
                          <ChevronRight className="w-4 h-4 text-blue-600" />
                        </button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </div>
      </main>
    </div>
  );
}
