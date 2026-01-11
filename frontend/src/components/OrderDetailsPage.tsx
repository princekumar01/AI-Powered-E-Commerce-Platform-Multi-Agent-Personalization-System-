import { useState } from 'react';
import { 
  ArrowLeft, 
  MapPin, 
  CheckCircle, 
  AlertTriangle, 
  Brain,
  FileText,
  Edit,
  Mail,
  Phone,
  User,
  ChevronDown,
  ChevronUp,
  Package,
  Sparkles
} from 'lucide-react';
import { Badge } from './ui/badge';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from './ui/collapsible';

interface OrderDetailsPageProps {
  orderId: string;
  onBack: () => void;
}

// Mock data for demonstration
const orderData = {
  'ORD-2024-8821': {
    orderId: 'ORD-2024-8821',
    userId: 'CUST-4521',
    customer: {
      name: 'John Smith',
      email: 'john.s***@email.com',
      phone: '(555) ***-8821',
    },
    previousAddress: {
      street: '123 Main Street, Apt 4B',
      city: 'New York',
      state: 'NY',
      zipCode: '10001',
      country: 'USA',
    },
    updatedAddress: {
      street: '456 Oak Avenue, Suite 200',
      city: 'Brooklyn',
      state: 'NY',
      zipCode: '11201',
      country: 'USA',
    },
    aiAnalysis: {
      deliverable: true,
      confidence: 95,
      estimatedDeliveryTime: '2-3 business days',
      message: 'Product is deliverable to the updated address.',
      details: 'Address verified against delivery zone database. All products in this order can be shipped to the new location.',
    },
    deliveryInstructions: 'Please ring doorbell twice. Leave package at the front desk if no one answers. Building has 24/7 security. Delivery window: 9 AM - 6 PM on weekdays.',
    items: [
      { name: 'Wireless Headphones', quantity: 1, price: 149.99 },
      { name: 'Phone Case', quantity: 2, price: 24.99 },
      { name: 'USB-C Cable', quantity: 1, price: 19.99 },
    ],
    totalAmount: 299.97,
    orderDate: '2024-12-30 14:25:10',
  },
};

export function OrderDetailsPage({ orderId, onBack }: OrderDetailsPageProps) {
  const [instructionsExpanded, setInstructionsExpanded] = useState(true);
  const order = orderData[orderId as keyof typeof orderData];

  if (!order) {
    return (
      <div className="p-8">
        <button onClick={onBack} className="flex items-center gap-2 text-blue-600 hover:text-blue-700">
          <ArrowLeft className="w-4 h-4" />
          Back to Orders
        </button>
        <p className="mt-4 text-muted-foreground">Order not found</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#fafafa]">
      {/* Header */}
      <header className="bg-white border-b border-border">
        <div className="px-8 py-4">
          <button 
            onClick={onBack} 
            className="flex items-center gap-2 text-blue-600 hover:text-blue-700 mb-3"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Orders
          </button>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
                <Package className="w-5 h-5 text-blue-600" />
              </div>
              <div>
                <h1 className="text-foreground">Order Details - UPDATED</h1>
                <p className="text-muted-foreground mt-0.5 text-sm">
                  Order ID: {order.orderId} • User ID: {order.userId}
                </p>
              </div>
            </div>
            <Badge className="bg-amber-50 text-amber-700 border-amber-200 hover:bg-amber-50">
              Address Updated
            </Badge>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="px-8 py-6 max-w-7xl mx-auto">
        <div className="grid grid-cols-3 gap-6">
          {/* Left Column - Main Information */}
          <div className="col-span-2 space-y-6">
            
            {/* Section 1: Updated Address */}
            <div className="bg-white rounded-lg border-2 border-amber-200 shadow-sm">
              <div className="px-6 py-4 bg-amber-50 border-b border-amber-200 rounded-t-lg">
                <div className="flex items-center gap-2">
                  <MapPin className="w-5 h-5 text-amber-700" />
                  <h2 className="text-amber-900">Customer Address</h2>
                  <Badge className="bg-amber-100 text-amber-800 border-amber-300 hover:bg-amber-100 ml-2">
                    Updated
                  </Badge>
                </div>
              </div>
              
              <div className="p-6">
                <div className="grid grid-cols-2 gap-6">
                  {/* Previous Address */}
                  <div className="space-y-2">
                    <div className="flex items-center gap-2 mb-3">
                      <div className="text-sm text-muted-foreground">Previous Address</div>
                    </div>
                    <div className="p-4 bg-gray-50 rounded-lg border border-gray-200 opacity-60">
                      <div className="text-foreground">{order.previousAddress.street}</div>
                      <div className="text-muted-foreground text-sm mt-1">
                        {order.previousAddress.city}, {order.previousAddress.state} {order.previousAddress.zipCode}
                      </div>
                      <div className="text-muted-foreground text-sm">
                        {order.previousAddress.country}
                      </div>
                    </div>
                  </div>

                  {/* Updated Address */}
                  <div className="space-y-2">
                    <div className="flex items-center gap-2 mb-3">
                      <div className="text-sm text-amber-700">New Address</div>
                      <CheckCircle className="w-4 h-4 text-amber-700" />
                    </div>
                    <div className="p-4 bg-amber-50 rounded-lg border-2 border-amber-300">
                      <div className="text-foreground">{order.updatedAddress.street}</div>
                      <div className="text-foreground text-sm mt-1">
                        {order.updatedAddress.city}, {order.updatedAddress.state} {order.updatedAddress.zipCode}
                      </div>
                      <div className="text-foreground text-sm">
                        {order.updatedAddress.country}
                      </div>
                    </div>
                  </div>
                </div>

                <div className="mt-4 flex gap-3">
                  <button className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
                    <Edit className="w-4 h-4" />
                    Re-edit Address
                  </button>
                </div>
              </div>
            </div>

            {/* Section 2: AI Analysis */}
            <div className={`bg-white rounded-lg border-2 shadow-sm ${
              order.aiAnalysis.deliverable 
                ? 'border-green-200' 
                : 'border-red-200'
            }`}>
              <div className={`px-6 py-4 border-b rounded-t-lg ${
                order.aiAnalysis.deliverable 
                  ? 'bg-green-50 border-green-200' 
                  : 'bg-red-50 border-red-200'
              }`}>
                <div className="flex items-center gap-2">
                  <Brain className={`w-5 h-5 ${
                    order.aiAnalysis.deliverable ? 'text-green-700' : 'text-red-700'
                  }`} />
                  <h2 className={order.aiAnalysis.deliverable ? 'text-green-900' : 'text-red-900'}>
                    AI Delivery Feasibility Analysis
                  </h2>
                  <Sparkles className={`w-4 h-4 ml-1 ${
                    order.aiAnalysis.deliverable ? 'text-green-600' : 'text-red-600'
                  }`} />
                </div>
              </div>
              
              <div className="p-6">
                {order.aiAnalysis.deliverable ? (
                  <div className="space-y-4">
                    <div className="flex items-start gap-3">
                      <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center flex-shrink-0">
                        <CheckCircle className="w-6 h-6 text-green-600" />
                      </div>
                      <div className="flex-1">
                        <div className="text-green-900 mb-1">
                          {order.aiAnalysis.message}
                        </div>
                        <div className="text-green-700 text-sm">
                          {order.aiAnalysis.details}
                        </div>
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-4 mt-4 pt-4 border-t border-green-200">
                      <div className="flex items-center gap-3 p-3 bg-green-50 rounded-lg">
                        <div className="text-sm text-green-700">Confidence Score</div>
                        <Badge className="bg-green-100 text-green-800 border-green-300 hover:bg-green-100 ml-auto">
                          {order.aiAnalysis.confidence}%
                        </Badge>
                      </div>
                      <div className="flex items-center gap-3 p-3 bg-green-50 rounded-lg">
                        <div className="text-sm text-green-700">Est. Delivery</div>
                        <Badge className="bg-green-100 text-green-800 border-green-300 hover:bg-green-100 ml-auto">
                          {order.aiAnalysis.estimatedDeliveryTime}
                        </Badge>
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <div className="flex items-start gap-3">
                      <div className="w-12 h-12 bg-red-100 rounded-full flex items-center justify-center flex-shrink-0">
                        <AlertTriangle className="w-6 h-6 text-red-600" />
                      </div>
                      <div className="flex-1">
                        <div className="text-red-900 mb-1">
                          Product cannot be delivered to this address.
                        </div>
                        <div className="text-red-700 text-sm">
                          Please contact support for alternatives or update the delivery address.
                        </div>
                      </div>
                    </div>

                    <div className="mt-4 pt-4 border-t border-red-200">
                      <button className="flex items-center gap-2 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors">
                        <Mail className="w-4 h-4" />
                        Contact Support
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Section 3: Delivery Instructions */}
            <div className="bg-white rounded-lg border border-border shadow-sm">
              <Collapsible open={instructionsExpanded} onOpenChange={setInstructionsExpanded}>
                <CollapsibleTrigger className="w-full">
                  <div className="px-6 py-4 border-b border-border flex items-center justify-between hover:bg-muted/20 transition-colors">
                    <div className="flex items-center gap-2">
                      <FileText className="w-5 h-5 text-blue-600" />
                      <h2 className="text-foreground">Instructions to Delivery Person</h2>
                    </div>
                    {instructionsExpanded ? (
                      <ChevronUp className="w-5 h-5 text-muted-foreground" />
                    ) : (
                      <ChevronDown className="w-5 h-5 text-muted-foreground" />
                    )}
                  </div>
                </CollapsibleTrigger>
                
                <CollapsibleContent>
                  <div className="p-6">
                    <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
                      <p className="text-foreground leading-relaxed">
                        {order.deliveryInstructions}
                      </p>
                    </div>
                    
                    <div className="mt-4">
                      <button className="flex items-center gap-2 px-4 py-2 bg-white border border-border rounded-lg hover:bg-muted/50 transition-colors">
                        <Edit className="w-4 h-4 text-foreground" />
                        Edit Instructions
                      </button>
                    </div>
                  </div>
                </CollapsibleContent>
              </Collapsible>
            </div>

            {/* Order Items */}
            <div className="bg-white rounded-lg border border-border shadow-sm">
              <div className="px-6 py-4 border-b border-border">
                <h2 className="text-foreground">Order Items</h2>
              </div>
              
              <div className="p-6">
                <div className="space-y-3">
                  {order.items.map((item, index) => (
                    <div key={index} className="flex items-center justify-between py-3 border-b border-border last:border-0">
                      <div className="flex-1">
                        <div className="text-foreground">{item.name}</div>
                        <div className="text-muted-foreground text-sm">Quantity: {item.quantity}</div>
                      </div>
                      <div className="text-foreground">
                        ${(item.price * item.quantity).toFixed(2)}
                      </div>
                    </div>
                  ))}
                </div>
                
                <div className="mt-4 pt-4 border-t-2 border-border flex items-center justify-between">
                  <div className="text-foreground">Total Amount</div>
                  <div className="text-foreground">${order.totalAmount.toFixed(2)}</div>
                </div>
              </div>
            </div>
          </div>

          {/* Right Column - Customer Information */}
          <div className="space-y-6">
            {/* Customer Info */}
            <div className="bg-white rounded-lg border border-border shadow-sm sticky top-6">
              <div className="px-6 py-4 border-b border-border">
                <div className="flex items-center gap-2">
                  <User className="w-5 h-5 text-blue-600" />
                  <h3 className="text-foreground">Customer Information</h3>
                </div>
              </div>
              
              <div className="p-6 space-y-4">
                <div>
                  <div className="text-sm text-muted-foreground mb-1">Name</div>
                  <div className="text-foreground">{order.customer.name}</div>
                </div>
                
                <div>
                  <div className="text-sm text-muted-foreground mb-1 flex items-center gap-1">
                    <Mail className="w-3.5 h-3.5" />
                    Email
                  </div>
                  <div className="text-foreground text-sm">{order.customer.email}</div>
                </div>
                
                <div>
                  <div className="text-sm text-muted-foreground mb-1 flex items-center gap-1">
                    <Phone className="w-3.5 h-3.5" />
                    Phone
                  </div>
                  <div className="text-foreground text-sm">{order.customer.phone}</div>
                </div>

                <div className="pt-4 border-t border-border">
                  <div className="text-sm text-muted-foreground mb-1">Order Date</div>
                  <div className="text-foreground text-sm">{order.orderDate}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
