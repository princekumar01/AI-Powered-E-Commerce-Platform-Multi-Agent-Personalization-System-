import { useState } from 'react';
import { ArrowLeft } from 'lucide-react';
import { OrdersList } from './OrdersList';
import { OrderDetailsPage } from './OrderDetailsPage';

interface TransactionManagementProps {
  onBack: () => void;
}

export function TransactionManagement({ onBack }: TransactionManagementProps) {
  const [selectedOrderId, setSelectedOrderId] = useState<string | null>(null);

  if (selectedOrderId) {
    return (
      <OrderDetailsPage 
        orderId={selectedOrderId} 
        onBack={() => setSelectedOrderId(null)} 
      />
    );
  }

  return (
    <div className="min-h-screen bg-[#fafafa]">
      {/* Back button */}
      <div className="bg-white border-b border-gray-200 px-8 py-4">
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-blue-600 hover:text-blue-700 transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to Admin Dashboard
        </button>
      </div>
      
      <OrdersList onSelectOrder={setSelectedOrderId} />
    </div>
  );
}
