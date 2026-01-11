import { useState } from 'react';
import { CheckCircle, XCircle, Eye, RotateCw, FileCheck } from 'lucide-react';
import { Badge } from '../ui/badge';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../ui/table';

interface SecurityTask {
  id: string;
  type: 'security' | 'compliance';
  status: 'passed' | 'failed' | 'pending';
  issueDescription: string;
  lastChecked: string;
  severity: 'low' | 'medium' | 'high';
}

const mockTasks: SecurityTask[] = [
  {
    id: 'SEC-2024-1001',
    type: 'security',
    status: 'failed',
    issueDescription: 'Data leak detected in payment module',
    lastChecked: '2024-12-30 14:28:33',
    severity: 'high',
  },
  {
    id: 'COM-2024-2001',
    type: 'compliance',
    status: 'passed',
    issueDescription: 'GDPR compliance verification',
    lastChecked: '2024-12-30 14:25:10',
    severity: 'low',
  },
  {
    id: 'SEC-2024-1002',
    type: 'security',
    status: 'pending',
    issueDescription: 'SSL certificate expiration check',
    lastChecked: '2024-12-30 14:22:45',
    severity: 'medium',
  },
  {
    id: 'COM-2024-2002',
    type: 'compliance',
    status: 'failed',
    issueDescription: 'PCI-DSS audit requirement missing',
    lastChecked: '2024-12-30 14:20:18',
    severity: 'high',
  },
  {
    id: 'SEC-2024-1003',
    type: 'security',
    status: 'passed',
    issueDescription: 'Database encryption validation',
    lastChecked: '2024-12-30 14:18:55',
    severity: 'low',
  },
  {
    id: 'COM-2024-2003',
    type: 'compliance',
    status: 'passed',
    issueDescription: 'SOC 2 Type II compliance check',
    lastChecked: '2024-12-30 14:16:33',
    severity: 'low',
  },
  {
    id: 'SEC-2024-1004',
    type: 'security',
    status: 'failed',
    issueDescription: 'Unauthorized API access detected',
    lastChecked: '2024-12-30 14:14:22',
    severity: 'high',
  },
  {
    id: 'COM-2024-2004',
    type: 'compliance',
    status: 'pending',
    issueDescription: 'Data retention policy review',
    lastChecked: '2024-12-30 14:12:08',
    severity: 'medium',
  },
];

export function SecurityComplianceDashboard() {
  const [tasks, setTasks] = useState<SecurityTask[]>(mockTasks);

  const handleRerun = (taskId: string) => {
    setTasks(tasks.map(task =>
      task.id === taskId ? { ...task, status: 'pending' as const } : task
    ));

    setTimeout(() => {
      setTasks(prev => prev.map(task =>
        task.id === taskId ? { ...task, status: 'passed' as const, lastChecked: new Date().toLocaleString() } : task
      ));
    }, 2000);
  };

  const handleApprove = (taskId: string) => {
    setTasks(tasks.map(task =>
      task.id === taskId ? { ...task, status: 'passed' as const } : task
    ));
  };

  const stats = {
    total: tasks.length,
    passed: tasks.filter(t => t.status === 'passed').length,
    failed: tasks.filter(t => t.status === 'failed').length,
    pending: tasks.filter(t => t.status === 'pending').length,
    security: tasks.filter(t => t.type === 'security').length,
    compliance: tasks.filter(t => t.type === 'compliance').length,
  };

  return (
    <div className="space-y-6">
      {/* Stats Cards - Horizontal Layout */}
      <div className="flex flex-row gap-4 overflow-x-auto pb-2">
        <div className="bg-white rounded-lg border border-border p-4 flex-1 min-w-[150px]">
          <div className="text-muted-foreground text-sm">Total Tasks</div>
          <div className="text-foreground mt-1 text-2xl font-semibold">{stats.total}</div>
        </div>
        <div className="bg-green-50 rounded-lg border border-green-200 p-4 flex-1 min-w-[150px]">
          <div className="text-green-700 text-sm">Passed</div>
          <div className="text-green-900 mt-1 text-2xl font-semibold">{stats.passed}</div>
        </div>
        <div className="bg-red-50 rounded-lg border border-red-200 p-4 flex-1 min-w-[150px]">
          <div className="text-red-700 text-sm">Failed</div>
          <div className="text-red-900 mt-1 text-2xl font-semibold">{stats.failed}</div>
        </div>
        <div className="bg-yellow-50 rounded-lg border border-yellow-200 p-4 flex-1 min-w-[150px]">
          <div className="text-yellow-700 text-sm">Pending</div>
          <div className="text-yellow-900 mt-1 text-2xl font-semibold">{stats.pending}</div>
        </div>
      </div>

      {/* Main Table */}
      <div className="bg-white rounded-lg border border-border">
        <div className="px-6 py-4 border-b border-border">
          <h2 className="text-foreground">Security & Compliance Tasks</h2>
          <p className="text-muted-foreground mt-1 text-sm">
            Real-time monitoring of security and compliance checks
          </p>
        </div>

        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Task ID</TableHead>
                <TableHead>Type</TableHead>
                <TableHead>Issue Description</TableHead>
                <TableHead>Severity</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Last Checked</TableHead>
                <TableHead className="text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {tasks.map((task) => (
                <TableRow key={task.id} className="hover:bg-muted/30">
                  <TableCell>
                    <span className="text-foreground">{task.id}</span>
                  </TableCell>
                  <TableCell>
                    {task.type === 'security' ? (
                      <Badge className="bg-blue-50 text-blue-700 border-blue-200 hover:bg-blue-50">
                        Security
                      </Badge>
                    ) : (
                      <Badge className="bg-purple-50 text-purple-700 border-purple-200 hover:bg-purple-50">
                        Compliance
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell>
                    <span className="text-foreground">{task.issueDescription}</span>
                  </TableCell>
                  <TableCell>
                    {task.severity === 'high' && (
                      <Badge className="bg-red-50 text-red-700 border-red-200 hover:bg-red-50">
                        High
                      </Badge>
                    )}
                    {task.severity === 'medium' && (
                      <Badge className="bg-yellow-50 text-yellow-700 border-yellow-200 hover:bg-yellow-50">
                        Medium
                      </Badge>
                    )}
                    {task.severity === 'low' && (
                      <Badge className="bg-green-50 text-green-700 border-green-200 hover:bg-green-50">
                        Low
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell>
                    {task.status === 'passed' && (
                      <Badge className="bg-green-50 text-green-700 border-green-200 hover:bg-green-50">
                        <CheckCircle className="w-3 h-3 mr-1" />
                        Passed
                      </Badge>
                    )}
                    {task.status === 'failed' && (
                      <Badge className="bg-red-50 text-red-700 border-red-200 hover:bg-red-50">
                        <XCircle className="w-3 h-3 mr-1" />
                        Failed
                      </Badge>
                    )}
                    {task.status === 'pending' && (
                      <Badge className="bg-yellow-50 text-yellow-700 border-yellow-200 hover:bg-yellow-50">
                        <RotateCw className="w-3 h-3 mr-1" />
                        Pending
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell>
                    <span className="text-muted-foreground text-sm">{task.lastChecked}</span>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center justify-end gap-2">
                      <button
                        className="p-1.5 hover:bg-blue-50 rounded transition-colors"
                        title="View Details"
                      >
                        <Eye className="w-4 h-4 text-blue-600" />
                      </button>
                      <button
                        onClick={() => handleRerun(task.id)}
                        className="p-1.5 hover:bg-purple-50 rounded transition-colors"
                        title="Re-run Security Check"
                      >
                        <RotateCw className="w-4 h-4 text-purple-600" />
                      </button>
                      {task.type === 'compliance' && (
                        <button
                          onClick={() => handleApprove(task.id)}
                          className="p-1.5 hover:bg-green-50 rounded transition-colors"
                          title="Approve Compliance Report"
                        >
                          <FileCheck className="w-4 h-4 text-green-600" />
                        </button>
                      )}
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
