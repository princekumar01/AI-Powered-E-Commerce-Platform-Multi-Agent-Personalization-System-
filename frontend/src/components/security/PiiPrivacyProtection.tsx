import { useState } from 'react';
import { Eye, EyeOff, FileText, Shield } from 'lucide-react';
import { Badge } from '../ui/badge';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../ui/table';

interface DataRecord {
  id: string;
  sensitiveInfoType: 'pii' | 'payment' | 'health' | 'financial';
  riskLevel: 'low' | 'high';
  lastAccessed: string;
  accessedBy: string;
  masked: boolean;
  dataPreview: string;
}

const mockRecords: DataRecord[] = [
  {
    id: 'REC-8821',
    sensitiveInfoType: 'payment',
    riskLevel: 'high',
    lastAccessed: '2024-12-30 14:28:10',
    accessedBy: 'admin@company.com',
    masked: false,
    dataPreview: 'Credit Card: 4532-****-****-8821',
  },
  {
    id: 'REC-8822',
    sensitiveInfoType: 'pii',
    riskLevel: 'high',
    lastAccessed: '2024-12-30 14:25:45',
    accessedBy: 'support@company.com',
    masked: true,
    dataPreview: 'SSN: ***-**-4521',
  },
  {
    id: 'REC-8823',
    sensitiveInfoType: 'financial',
    riskLevel: 'high',
    lastAccessed: '2024-12-30 14:22:33',
    accessedBy: 'finance@company.com',
    masked: false,
    dataPreview: 'Bank Account: 123456789012',
  },
  {
    id: 'REC-8824',
    sensitiveInfoType: 'pii',
    riskLevel: 'low',
    lastAccessed: '2024-12-30 14:20:18',
    accessedBy: 'user@company.com',
    masked: true,
    dataPreview: 'Email: j***@example.com',
  },
  {
    id: 'REC-8825',
    sensitiveInfoType: 'health',
    riskLevel: 'high',
    lastAccessed: '2024-12-30 14:18:55',
    accessedBy: 'medical@company.com',
    masked: false,
    dataPreview: 'Medical ID: MED-7821093',
  },
  {
    id: 'REC-8826',
    sensitiveInfoType: 'payment',
    riskLevel: 'high',
    lastAccessed: '2024-12-30 14:16:33',
    accessedBy: 'billing@company.com',
    masked: true,
    dataPreview: 'PayPal: ***@example.com',
  },
  {
    id: 'REC-8827',
    sensitiveInfoType: 'pii',
    riskLevel: 'low',
    lastAccessed: '2024-12-30 14:14:22',
    accessedBy: 'support@company.com',
    masked: true,
    dataPreview: 'Phone: (***) ***-5521',
  },
  {
    id: 'REC-8828',
    sensitiveInfoType: 'financial',
    riskLevel: 'high',
    lastAccessed: '2024-12-30 14:12:08',
    accessedBy: 'admin@company.com',
    masked: false,
    dataPreview: 'Tax ID: 98-7654321',
  },
];

export function PiiPrivacyProtection() {
  const [records, setRecords] = useState<DataRecord[]>(mockRecords);

  const handleMask = (recordId: string) => {
    setRecords(records.map(record =>
      record.id === recordId ? { ...record, masked: true } : record
    ));
  };

  const stats = {
    total: records.length,
    highRisk: records.filter(r => r.riskLevel === 'high').length,
    masked: records.filter(r => r.masked).length,
    unmasked: records.filter(r => !r.masked).length,
  };

  const getSensitiveTypeColor = (type: string) => {
    switch (type) {
      case 'payment':
        return 'bg-purple-50 text-purple-700 border-purple-200';
      case 'pii':
        return 'bg-blue-50 text-blue-700 border-blue-200';
      case 'health':
        return 'bg-red-50 text-red-700 border-red-200';
      case 'financial':
        return 'bg-orange-50 text-orange-700 border-orange-200';
      default:
        return 'bg-gray-50 text-gray-700 border-gray-200';
    }
  };

  return (
    <div className="space-y-6">
      {/* Stats Cards - Horizontal Layout */}
      <div className="flex flex-row gap-4 overflow-x-auto pb-2">
        <div className="bg-white rounded-lg border border-border p-4 flex-1 min-w-[150px]">
          <div className="text-muted-foreground text-sm">Total Records</div>
          <div className="text-foreground mt-1 text-2xl font-semibold">{stats.total}</div>
        </div>
        <div className="bg-red-50 rounded-lg border border-red-200 p-4 flex-1 min-w-[150px]">
          <div className="text-red-700 text-sm">High Risk</div>
          <div className="text-red-900 mt-1 text-2xl font-semibold">{stats.highRisk}</div>
        </div>
        <div className="bg-green-50 rounded-lg border border-green-200 p-4 flex-1 min-w-[150px]">
          <div className="text-green-700 text-sm">Masked</div>
          <div className="text-green-900 mt-1 text-2xl font-semibold">{stats.masked}</div>
        </div>
        <div className="bg-yellow-50 rounded-lg border border-yellow-200 p-4 flex-1 min-w-[150px]">
          <div className="text-yellow-700 text-sm">Unmasked</div>
          <div className="text-yellow-900 mt-1 text-2xl font-semibold">{stats.unmasked}</div>
        </div>
      </div>

      {/* Main Table */}
      <div className="bg-white rounded-lg border border-border">
        <div className="px-6 py-4 border-b border-border">
          <h2 className="text-foreground">PII & Data Privacy Protection</h2>
          <p className="text-muted-foreground mt-1 text-sm">
            Sensitive data monitoring and compliance management
          </p>
        </div>

        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Record ID</TableHead>
                <TableHead>Sensitive Info Type</TableHead>
                <TableHead>Data Preview</TableHead>
                <TableHead>Risk Level</TableHead>
                <TableHead>Masked</TableHead>
                <TableHead>Last Accessed</TableHead>
                <TableHead>Accessed By</TableHead>
                <TableHead className="text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {records.map((record) => (
                <TableRow key={record.id} className="hover:bg-muted/30">
                  <TableCell>
                    <span className="text-foreground">{record.id}</span>
                  </TableCell>
                  <TableCell>
                    <Badge className={`${getSensitiveTypeColor(record.sensitiveInfoType)} hover:${getSensitiveTypeColor(record.sensitiveInfoType)}`}>
                      {record.sensitiveInfoType === 'pii' && 'PII'}
                      {record.sensitiveInfoType === 'payment' && 'Payment Info'}
                      {record.sensitiveInfoType === 'health' && 'Health Data'}
                      {record.sensitiveInfoType === 'financial' && 'Financial Data'}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center gap-2">
                      {record.masked ? (
                        <EyeOff className="w-3.5 h-3.5 text-green-600" />
                      ) : (
                        <Eye className="w-3.5 h-3.5 text-red-600" />
                      )}
                      <span className="text-foreground text-sm font-mono">
                        {record.dataPreview}
                      </span>
                    </div>
                  </TableCell>
                  <TableCell>
                    {record.riskLevel === 'high' ? (
                      <Badge className="bg-red-50 text-red-700 border-red-200 hover:bg-red-50">
                        High Risk
                      </Badge>
                    ) : (
                      <Badge className="bg-green-50 text-green-700 border-green-200 hover:bg-green-50">
                        Low Risk
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell>
                    {record.masked ? (
                      <Badge className="bg-green-50 text-green-700 border-green-200 hover:bg-green-50">
                        <Shield className="w-3 h-3 mr-1" />
                        Yes
                      </Badge>
                    ) : (
                      <Badge className="bg-red-50 text-red-700 border-red-200 hover:bg-red-50">
                        <Eye className="w-3 h-3 mr-1" />
                        No
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell>
                    <span className="text-muted-foreground text-sm">{record.lastAccessed}</span>
                  </TableCell>
                  <TableCell>
                    <span className="text-muted-foreground text-sm">{record.accessedBy}</span>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center justify-end gap-2">
                      <button
                        className="p-1.5 hover:bg-blue-50 rounded transition-colors"
                        title="View Details"
                      >
                        <Eye className="w-4 h-4 text-blue-600" />
                      </button>
                      {!record.masked && (
                        <button
                          onClick={() => handleMask(record.id)}
                          className="p-1.5 hover:bg-green-50 rounded transition-colors"
                          title="Mask PII"
                        >
                          <EyeOff className="w-4 h-4 text-green-600" />
                        </button>
                      )}
                      <button
                        className="p-1.5 hover:bg-purple-50 rounded transition-colors"
                        title="Review Audit Logs"
                      >
                        <FileText className="w-4 h-4 text-purple-600" />
                      </button>
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </div>
    </div>
  );
}
