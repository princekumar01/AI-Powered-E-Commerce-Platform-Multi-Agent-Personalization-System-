import { useState } from 'react';
import { Eye, Download, Filter, Activity, User, Shield, Database } from 'lucide-react';
import { Badge } from '../ui/badge';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../ui/table';
import { ScrollArea } from '../ui/scroll-area';

interface AuditLog {
  id: string;
  action: string;
  actionType: 'login' | 'data_access' | 'data_masking' | 'security_check' | 'config_change';
  timestamp: string;
  userAgent: string;
  ipAddress: string;
  status: 'success' | 'failed' | 'warning';
  details: string;
}

const mockLogs: AuditLog[] = [
  {
    id: 'LOG-9923441',
    action: 'User Login',
    actionType: 'login',
    timestamp: '2024-12-30 14:29:45',
    userAgent: 'admin@company.com',
    ipAddress: '192.168.1.100',
    status: 'success',
    details: 'Successful login from trusted IP',
  },
  {
    id: 'LOG-9923442',
    action: 'PII Data Access',
    actionType: 'data_access',
    timestamp: '2024-12-30 14:28:33',
    userAgent: 'support@company.com',
    ipAddress: '192.168.1.105',
    status: 'warning',
    details: 'Accessed customer SSN records',
  },
  {
    id: 'LOG-9923443',
    action: 'Data Masking Applied',
    actionType: 'data_masking',
    timestamp: '2024-12-30 14:27:22',
    userAgent: 'system-auto',
    ipAddress: 'internal',
    status: 'success',
    details: 'Auto-masked credit card data for compliance',
  },
  {
    id: 'LOG-9923444',
    action: 'Failed Login Attempt',
    actionType: 'login',
    timestamp: '2024-12-30 14:26:15',
    userAgent: 'unknown@external.com',
    ipAddress: '45.123.78.90',
    status: 'failed',
    details: 'Multiple failed authentication attempts',
  },
  {
    id: 'LOG-9923445',
    action: 'Security Check Executed',
    actionType: 'security_check',
    timestamp: '2024-12-30 14:25:08',
    userAgent: 'security-scanner',
    ipAddress: 'internal',
    status: 'success',
    details: 'SSL certificate validation completed',
  },
  {
    id: 'LOG-9923446',
    action: 'Configuration Change',
    actionType: 'config_change',
    timestamp: '2024-12-30 14:23:55',
    userAgent: 'admin@company.com',
    ipAddress: '192.168.1.100',
    status: 'success',
    details: 'Updated firewall rules',
  },
  {
    id: 'LOG-9923447',
    action: 'Database Query',
    actionType: 'data_access',
    timestamp: '2024-12-30 14:22:41',
    userAgent: 'api-service',
    ipAddress: 'internal',
    status: 'success',
    details: 'Retrieved payment information',
  },
  {
    id: 'LOG-9923448',
    action: 'User Login',
    actionType: 'login',
    timestamp: '2024-12-30 14:21:30',
    userAgent: 'finance@company.com',
    ipAddress: '192.168.1.110',
    status: 'success',
    details: 'Successful login with 2FA',
  },
  {
    id: 'LOG-9923449',
    action: 'Unauthorized Access Blocked',
    actionType: 'security_check',
    timestamp: '2024-12-30 14:20:18',
    userAgent: 'unknown',
    ipAddress: '103.45.67.89',
    status: 'failed',
    details: 'Blocked suspicious API call',
  },
  {
    id: 'LOG-9923450',
    action: 'Data Export',
    actionType: 'data_access',
    timestamp: '2024-12-30 14:19:05',
    userAgent: 'compliance@company.com',
    ipAddress: '192.168.1.115',
    status: 'warning',
    details: 'Exported customer data for audit',
  },
  {
    id: 'LOG-9923451',
    action: 'Password Reset',
    actionType: 'config_change',
    timestamp: '2024-12-30 14:17:50',
    userAgent: 'user@company.com',
    ipAddress: '192.168.1.120',
    status: 'success',
    details: 'Password reset via email verification',
  },
  {
    id: 'LOG-9923452',
    action: 'Security Scan',
    actionType: 'security_check',
    timestamp: '2024-12-30 14:16:35',
    userAgent: 'security-scanner',
    ipAddress: 'internal',
    status: 'success',
    details: 'Vulnerability scan completed - no issues',
  },
];

export function AuditLogs() {
  const [logs] = useState<AuditLog[]>(mockLogs);
  const [filterType, setFilterType] = useState<string>('all');

  const filteredLogs = filterType === 'all' 
    ? logs 
    : logs.filter(log => log.actionType === filterType);

  const getActionIcon = (actionType: string) => {
    switch (actionType) {
      case 'login':
        return <User className="w-3.5 h-3.5" />;
      case 'data_access':
        return <Database className="w-3.5 h-3.5" />;
      case 'data_masking':
        return <Shield className="w-3.5 h-3.5" />;
      case 'security_check':
        return <Shield className="w-3.5 h-3.5" />;
      case 'config_change':
        return <Activity className="w-3.5 h-3.5" />;
      default:
        return <Activity className="w-3.5 h-3.5" />;
    }
  };

  const stats = {
    total: logs.length,
    success: logs.filter(l => l.status === 'success').length,
    failed: logs.filter(l => l.status === 'failed').length,
    warning: logs.filter(l => l.status === 'warning').length,
  };

  return (
    <div className="space-y-6">
      {/* Stats Cards - Horizontal Layout */}
      <div className="flex flex-row gap-4 overflow-x-auto pb-2">
        <div className="bg-white rounded-lg border border-border p-4 flex-1 min-w-[150px]">
          <div className="text-muted-foreground text-sm">Total Logs</div>
          <div className="text-foreground mt-1 text-2xl font-semibold">{stats.total}</div>
        </div>
        <div className="bg-green-50 rounded-lg border border-green-200 p-4 flex-1 min-w-[150px]">
          <div className="text-green-700 text-sm">Success</div>
          <div className="text-green-900 mt-1 text-2xl font-semibold">{stats.success}</div>
        </div>
        <div className="bg-red-50 rounded-lg border border-red-200 p-4 flex-1 min-w-[150px]">
          <div className="text-red-700 text-sm">Failed</div>
          <div className="text-red-900 mt-1 text-2xl font-semibold">{stats.failed}</div>
        </div>
        <div className="bg-yellow-50 rounded-lg border border-yellow-200 p-4 flex-1 min-w-[150px]">
          <div className="text-yellow-700 text-sm">Warnings</div>
          <div className="text-yellow-900 mt-1 text-2xl font-semibold">{stats.warning}</div>
        </div>
      </div>

      {/* Filter Bar */}
      <div className="bg-white rounded-lg border border-border p-4">
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-muted-foreground" />
          <span className="text-sm text-foreground">Filter by action type:</span>
          <div className="flex gap-2 ml-2">
            <button
              onClick={() => setFilterType('all')}
              className={`px-3 py-1 rounded text-sm transition-colors ${
                filterType === 'all' 
                  ? 'bg-primary text-primary-foreground' 
                  : 'bg-muted text-muted-foreground hover:bg-muted/80'
              }`}
            >
              All
            </button>
            <button
              onClick={() => setFilterType('login')}
              className={`px-3 py-1 rounded text-sm transition-colors ${
                filterType === 'login' 
                  ? 'bg-primary text-primary-foreground' 
                  : 'bg-muted text-muted-foreground hover:bg-muted/80'
              }`}
            >
              Login
            </button>
            <button
              onClick={() => setFilterType('data_access')}
              className={`px-3 py-1 rounded text-sm transition-colors ${
                filterType === 'data_access' 
                  ? 'bg-primary text-primary-foreground' 
                  : 'bg-muted text-muted-foreground hover:bg-muted/80'
              }`}
            >
              Data Access
            </button>
            <button
              onClick={() => setFilterType('security_check')}
              className={`px-3 py-1 rounded text-sm transition-colors ${
                filterType === 'security_check' 
                  ? 'bg-primary text-primary-foreground' 
                  : 'bg-muted text-muted-foreground hover:bg-muted/80'
              }`}
            >
              Security Check
            </button>
          </div>
          <button
            className="ml-auto flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
          >
            <Download className="w-4 h-4" />
            Export Logs
          </button>
        </div>
      </div>

      {/* Logs Table */}
      <div className="bg-white rounded-lg border border-border">
        <div className="px-6 py-4 border-b border-border">
          <h2 className="text-foreground">Audit Logs</h2>
          <p className="text-muted-foreground mt-1 text-sm">
            Real-time monitoring of system actions and user activity
          </p>
        </div>

        <ScrollArea className="h-[600px]">
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Log ID</TableHead>
                  <TableHead>Action</TableHead>
                  <TableHead>Timestamp</TableHead>
                  <TableHead>User/Agent</TableHead>
                  <TableHead>IP Address</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Details</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredLogs.map((log) => (
                  <TableRow key={log.id} className="hover:bg-muted/30">
                    <TableCell>
                      <span className="text-foreground text-sm">{log.id}</span>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-2">
                        {getActionIcon(log.actionType)}
                        <span className="text-foreground">{log.action}</span>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className="text-muted-foreground text-sm">{log.timestamp}</span>
                    </TableCell>
                    <TableCell>
                      <span className="text-foreground text-sm">{log.userAgent}</span>
                    </TableCell>
                    <TableCell>
                      <span className="text-muted-foreground text-sm font-mono">{log.ipAddress}</span>
                    </TableCell>
                    <TableCell>
                      {log.status === 'success' && (
                        <Badge className="bg-green-50 text-green-700 border-green-200 hover:bg-green-50">
                          Success
                        </Badge>
                      )}
                      {log.status === 'failed' && (
                        <Badge className="bg-red-50 text-red-700 border-red-200 hover:bg-red-50">
                          Failed
                        </Badge>
                      )}
                      {log.status === 'warning' && (
                        <Badge className="bg-yellow-50 text-yellow-700 border-yellow-200 hover:bg-yellow-50">
                          Warning
                        </Badge>
                      )}
                    </TableCell>
                    <TableCell>
                      <span className="text-muted-foreground text-sm">{log.details}</span>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center justify-end">
                        <button
                          className="p-1.5 hover:bg-blue-50 rounded transition-colors"
                          title="View Log Details"
                        >
                          <Eye className="w-4 h-4 text-blue-600" />
                        </button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        </ScrollArea>
      </div>
    </div>
  );
}
