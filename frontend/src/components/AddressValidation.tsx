import { useState } from 'react';
import { ArrowLeft, MapPin, CheckCircle, XCircle, AlertCircle } from 'lucide-react';

interface AddressValidationProps {
  onBack: () => void;
}

interface ValidationResult {
  order_id: number;
  format_valid: boolean;
  landmarks: string[];
  deliverable: boolean;
  confidence: number;
  vector_matches: number;
  llm_calls: number;
  reasoning: string;
  enhanced_address: string;
  delivery_instructions: string;
  error?: string;
}

export function AddressValidation({ onBack }: AddressValidationProps) {
  const [orderId, setOrderId] = useState('');
  const [validationResult, setValidationResult] = useState<ValidationResult | null>(null);
  const [loading, setLoading] = useState(false);

  const handleValidateAddress = async () => {
    if (!orderId) return;
    
    setLoading(true);
    try {
      const response = await fetch(`http://127.0.0.1:8000/validate-address/${orderId}`);
      const result = await response.json();
      setValidationResult(result);
    } catch (error) {
      console.error('Address validation failed:', error);
      setValidationResult({
        order_id: parseInt(orderId),
        format_valid: false,
        landmarks: [],
        deliverable: false,
        confidence: 0,
        vector_matches: 0,
        llm_calls: 0,
        reasoning: 'Validation failed',
        enhanced_address: 'N/A',
        delivery_instructions: 'N/A',
        error: 'Failed to validate address'
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#fafafa]">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-8 py-4">
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-blue-600 hover:text-blue-700 transition-colors mb-4"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to Admin Dashboard
        </button>
        <h1 className="text-2xl font-bold text-gray-900">Address Validation</h1>
        <p className="text-gray-600">Validate customer delivery addresses</p>
      </div>

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-8 py-8">
        {/* Input Section */}
        <div className="bg-white rounded-lg shadow-sm border p-6 mb-8">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Validate Address by Order ID</h2>
          <div className="flex gap-4">
            <input
              type="number"
              value={orderId}
              onChange={(e) => setOrderId(e.target.value)}
              placeholder="Enter Order ID"
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <button
              onClick={handleValidateAddress}
              disabled={!orderId || loading}
              className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              <MapPin className="w-4 h-4" />
              {loading ? 'Validating...' : 'Validate'}
            </button>
          </div>
        </div>

        {/* Results Section */}
        {validationResult && (
          <div className="bg-white rounded-lg shadow-sm border p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-6">Validation Results for Order #{validationResult.order_id}</h3>
            
            {validationResult.error ? (
              <div className="flex items-center gap-3 p-4 bg-red-50 border border-red-200 rounded-lg">
                <XCircle className="w-5 h-5 text-red-500" />
                <span className="text-red-700">{validationResult.error}</span>
              </div>
            ) : (
              <div className="space-y-6">
                {/* Status Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className={`p-4 rounded-lg border ${validationResult.format_valid ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'}`}>
                    <div className="flex items-center gap-2">
                      {validationResult.format_valid ? (
                        <CheckCircle className="w-5 h-5 text-green-500" />
                      ) : (
                        <XCircle className="w-5 h-5 text-red-500" />
                      )}
                      <span className="font-medium">Format Valid</span>
                    </div>
                    <p className="text-sm text-gray-600 mt-1">
                      {validationResult.format_valid ? 'Address format is correct' : 'Address format needs correction'}
                    </p>
                  </div>

                  <div className={`p-4 rounded-lg border ${validationResult.deliverable ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'}`}>
                    <div className="flex items-center gap-2">
                      {validationResult.deliverable ? (
                        <CheckCircle className="w-5 h-5 text-green-500" />
                      ) : (
                        <XCircle className="w-5 h-5 text-red-500" />
                      )}
                      <span className="font-medium">Deliverable</span>
                    </div>
                    <p className="text-sm text-gray-600 mt-1">
                      {validationResult.deliverable ? 'Address is deliverable' : 'Address may not be deliverable'}
                    </p>
                  </div>

                  <div className="p-4 rounded-lg border bg-blue-50 border-blue-200">
                    <div className="flex items-center gap-2">
                      <AlertCircle className="w-5 h-5 text-blue-500" />
                      <span className="font-medium">Confidence</span>
                    </div>
                    <p className="text-sm text-gray-600 mt-1">
                      {(validationResult.confidence * 100).toFixed(1)}% confidence
                    </p>
                  </div>
                </div>

                {/* Details */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Enhanced Address</h4>
                    <p className="text-gray-700 bg-gray-50 p-3 rounded-lg">{validationResult.enhanced_address}</p>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Delivery Instructions</h4>
                    <p className="text-gray-700 bg-gray-50 p-3 rounded-lg">{validationResult.delivery_instructions}</p>
                  </div>
                </div>

                {validationResult.landmarks.length > 0 && (
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Nearby Landmarks</h4>
                    <div className="flex flex-wrap gap-2">
                      {validationResult.landmarks.map((landmark, index) => (
                        <span key={index} className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm">
                          {landmark}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                <div>
                  <h4 className="font-medium text-gray-900 mb-2">AI Reasoning</h4>
                  <p className="text-gray-700 bg-gray-50 p-3 rounded-lg">{validationResult.reasoning}</p>
                </div>

                {/* Technical Details */}
                <div className="grid grid-cols-2 gap-4 pt-4 border-t">
                  <div>
                    <span className="text-sm text-gray-500">Vector Matches:</span>
                    <span className="ml-2 font-medium">{validationResult.vector_matches}</span>
                  </div>
                  <div>
                    <span className="text-sm text-gray-500">LLM Calls:</span>
                    <span className="ml-2 font-medium">{validationResult.llm_calls}</span>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
