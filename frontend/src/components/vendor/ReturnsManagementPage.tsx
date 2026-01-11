import { CheckCircle, XCircle, Clock, Brain, AlertCircle } from 'lucide-react';
import { ReturnRequest } from '../../data/vendorMockData';
import { useState, useEffect } from 'react';

interface ReturnsManagementPageProps {
  returnRequests: ReturnRequest[];
  onApproveReturn: (returnId: string) => void;
  onRejectReturn: (returnId: string) => void;
}

interface AIAnalysis {
  order_id: number;
  status: string;
  reason: string;
  special_handling: boolean;
  refund_type: string;
  priority: string;
  confidence_score: number;
  ai_reasoning: string;
}

export function ReturnsManagementPage({
  returnRequests,
  onApproveReturn,
  onRejectReturn,
}: ReturnsManagementPageProps) {
  const [returns, setReturns] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [aiAnalysis, setAiAnalysis] = useState<{[key: string]: AIAnalysis}>({});
  const [analyzingReturn, setAnalyzingReturn] = useState<string | null>(null);

  useEffect(() => {
    fetchReturns();
  }, []);

  const fetchReturns = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/api/store-manager/returns');
      const result = await response.json();
      if (result.success) {
        setReturns(result.returns);
      }
    } catch (error) {
      console.error('Error fetching returns:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAIAnalysis = async (returnId: string, reason: string) => {
    setAnalyzingReturn(returnId);
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/store-manager/returns/${returnId}/ai-analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason })
      });
      
      const result = await response.json();
      if (result.success) {
        setAiAnalysis(prev => ({ ...prev, [returnId]: result.analysis }));
      } else {
        alert('AI Analysis failed: ' + result.error);
      }
    } catch (error) {
      alert('Error during AI analysis');
    } finally {
      setAnalyzingReturn(null);
    }
  };
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Pending':
        return 'bg-yellow-100 text-yellow-700';
      case 'Approved':
        return 'bg-green-100 text-green-700';
      case 'Rejected':
        return 'bg-red-100 text-red-700';
      default:
        return 'bg-gray-100 text-gray-700';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'Pending':
        return <Clock className="w-4 h-4" />;
      case 'Approved':
        return <CheckCircle className="w-4 h-4" />;
      case 'Rejected':
        return <XCircle className="w-4 h-4" />;
      default:
        return null;
    }
  };

  const statusCounts = {
    Pending: returns.filter(r => r.status === 'Pending' || r.status === 'Pending AI Analysis').length,
    Approved: returns.filter(r => r.status === 'Approved').length,
    Rejected: returns.filter(r => r.status === 'Rejected').length,
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': return 'text-red-600 bg-red-50';
      case 'medium': return 'text-yellow-600 bg-yellow-50';
      case 'low': return 'text-green-600 bg-green-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  if (loading) {
    return (
      <div className="p-8 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full mx-auto mb-4"></div>
          <p>Loading returns...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="mb-2">Returns Management</h1>
        <p className="text-gray-600">Process and manage customer return requests</p>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-yellow-500">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Pending</p>
            <Clock className="w-8 h-8 text-yellow-500" />
          </div>
          <p className="text-yellow-600">{statusCounts.Pending}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-500">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Approved</p>
            <CheckCircle className="w-8 h-8 text-green-500" />
          </div>
          <p className="text-green-600">{statusCounts.Approved}</p>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-red-500">
          <div className="flex items-center justify-between mb-2">
            <p className="text-gray-600">Rejected</p>
            <XCircle className="w-8 h-8 text-red-500" />
          </div>
          <p className="text-red-600">{statusCounts.Rejected}</p>
        </div>
      </div>

      {/* Return Requests Table */}
      <div className="bg-white rounded-lg shadow-md overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200">
          <h2>Return Requests</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Return ID
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Order ID
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Items
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Reason
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Created Date
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {returns.map((returnRequest) => {
                const analysis = aiAnalysis[returnRequest.id];
                return (
                  <tr key={returnRequest.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="font-medium text-gray-900">
                        {returnRequest.id}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-600">
                      {returnRequest.orderId}
                    </td>
                    <td className="px-6 py-4">
                      <div className="space-y-1">
                        {returnRequest.items ? returnRequest.items.map((item: any, index: number) => (
                          <div key={index} className="text-sm">
                            <span className="text-gray-900">{item.name}</span>
                            <span className="text-gray-500"> x{item.quantity}</span>
                          </div>
                        )) : (
                          <div className="text-sm">
                            <span className="text-gray-900">{returnRequest.productName || 'Product'}</span>
                          </div>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <span className="text-gray-600 text-sm">{returnRequest.reason}</span>
                      {analysis && (
                        <div className="mt-2 p-2 bg-blue-50 rounded border">
                          <div className="flex items-center gap-2 mb-1">
                            <Brain className="w-4 h-4 text-blue-600" />
                            <span className="text-xs font-medium text-blue-800">AI Analysis</span>
                            <span className={`px-2 py-1 rounded text-xs ${getPriorityColor(analysis.priority)}`}>
                              {analysis.priority} priority
                            </span>
                          </div>
                          <p className="text-xs text-blue-700 mb-1">{analysis.ai_reasoning}</p>
                          <p className="text-xs text-blue-600">Recommendation: {analysis.status}</p>
                          <p className="text-xs text-blue-600">Confidence: {(analysis.confidence_score * 100).toFixed(0)}%</p>
                        </div>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-600">
                      {returnRequest.createdDate}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span
                        className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-sm ${getStatusColor(
                          returnRequest.status
                        )}`}
                      >
                        {getStatusIcon(returnRequest.status)}
                        {returnRequest.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {returnRequest.status === 'Pending' || returnRequest.status === 'Pending AI Analysis' ? (
                        <div className="flex flex-col gap-2">
                          {returnRequest.needsAiAnalysis && !analysis && (
                            <button
                              onClick={() => handleAIAnalysis(returnRequest.id, returnRequest.reason)}
                              disabled={analyzingReturn === returnRequest.id}
                              className="inline-flex items-center gap-1 px-3 py-1 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors text-sm disabled:opacity-50"
                            >
                              <Brain className="w-4 h-4" />
                              {analyzingReturn === returnRequest.id ? 'Analyzing...' : 'AI Analysis'}
                            </button>
                          )}
                          <div className="flex gap-2">
                            <button
                              onClick={() => onApproveReturn(returnRequest.id)}
                              className="inline-flex items-center gap-1 px-3 py-1 bg-green-600 text-white rounded hover:bg-green-700 transition-colors text-sm"
                            >
                              <CheckCircle className="w-4 h-4" />
                              Approve
                            </button>
                            <button
                              onClick={() => onRejectReturn(returnRequest.id)}
                              className="inline-flex items-center gap-1 px-3 py-1 bg-red-600 text-white rounded hover:bg-red-700 transition-colors text-sm"
                            >
                              <XCircle className="w-4 h-4" />
                              Reject
                            </button>
                          </div>
                        </div>
                      ) : (
                        <span className="text-gray-500 text-sm">No actions available</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
