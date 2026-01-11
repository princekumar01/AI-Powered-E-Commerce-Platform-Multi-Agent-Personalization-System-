import { useState } from 'react';
import { Shield, ShieldAlert, Eye, CheckCircle, Bell, Activity } from 'lucide-react';
import { Badge } from '../ui/badge';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../ui/table';

interface SecurityIncident {
  id: string;
  attackType: 'ddos' | 'unauthorized_access' | 'sql_injection' | 'xss' | 'brute_force' | 'malware';
  threatLevel: 'low' | 'medium' | 'high' | 'critical';
  resolutionStatus: 'open' | 'investigating' | 'mitigated' | 'resolved';
  detectedAt: string;
  targetResource: string;
  sourceIp: string;
  attempts: number;
}

const mockIncidents: SecurityIncident[] = [
  {
    id: 'INC-2024-7821',
    attackType: 'ddos',
    threatLevel: 'critical',
    resolutionStatus: 'investigating',
    detectedAt: '2024-12-30 14:28:45',
    targetResource: 'api.company.com',
    sourceIp: '45.123.78.90',
    attempts: 15420,
  },
  {
    id: 'INC-2024-7822',
    attackType: 'unauthorized_access',
    threatLevel: 'high',
    resolutionStatus: 'mitigated',
    detectedAt: '2024-12-30 14:25:33',
    targetResource: '/admin/dashboard',
    sourceIp: '103.45.67.89',
    attempts: 47,
  },
  {
    id: 'INC-2024-7823',
    attackType: 'sql_injection',
    threatLevel: 'high',
    resolutionStatus: 'resolved',
    detectedAt: '2024-12-30 14:22:18',
    targetResource: '/api/search',
    sourceIp: '78.90.12.34',
    attempts: 12,
  },
  {
    id: 'INC-2024-7824',
    attackType: 'brute_force',
    threatLevel: 'medium',
    resolutionStatus: 'mitigated',
    detectedAt: '2024-12-30 14:20:05',
    targetResource: '/login',
    sourceIp: '190.23.45.67',
    attempts: 156,
  },
  {
    id: 'INC-2024-7825',
    attackType: 'xss',
    threatLevel: 'medium',
    resolutionStatus: 'resolved',
    detectedAt: '2024-12-30 14:18:42',
    targetResource: '/comments',
    sourceIp: '67.89.123.45',
    attempts: 3,
  },
  {
    id: 'INC-2024-7826',
    attackType: 'malware',
    threatLevel: 'critical',
    resolutionStatus: 'open',
    detectedAt: '2024-12-30 14:16:28',
    targetResource: '/upload',
    sourceIp: '156.78.90.12',
    attempts: 1,
  },
  {
    id: 'INC-2024-7827',
    attackType: 'unauthorized_access',
    threatLevel: 'low',
    resolutionStatus: 'resolved',
    detectedAt: '2024-12-30 14:14:15',
    targetResource: '/api/users',
    sourceIp: '234.56.78.90',
    attempts: 8,
  },
  {
    id: 'INC-2024-7828',
    attackType: 'ddos',
    threatLevel: 'high',
    resolutionStatus: 'investigating',
    detectedAt: '2024-12-30 14:12:03',
    targetResource: 'checkout.company.com',
    sourceIp: '89.123.45.67',
    attempts: 8934,
  },
];

export function AttackPrevention() {
  const [incidents, setIncidents] = useState<SecurityIncident[]>(mockIncidents);

  const handleMarkResolved = (incidentId: string) => {
    setIncidents(incidents.map(incident =>
      incident.id === incidentId ? { ...incident, resolutionStatus: 'resolved' as const } : incident
    ));
  };

  const stats = {
    total: incidents.length,
    critical: incidents.filter(i => i.threatLevel === 'critical').length,
    open: incidents.filter(i => i.resolutionStatus === 'open' || i.resolutionStatus === 'investigating').length,
    resolved: incidents.filter(i => i.resolutionStatus === 'resolved').length,
  };

  const getAttackTypeLabel = (type: string) => {
    switch (type) {
      case 'ddos':
        return 'DDoS Attack';
      case 'unauthorized_access':
        return 'Unauthorized Access';
      case 'sql_injection':
        return 'SQL Injection';
      case 'xss':
        return 'XSS Attack';
      case 'brute_force':
        return 'Brute Force';
      case 'malware':
        return 'Malware Detection';
      default:
        return type;
    }
  };

  return (
    <div className="space-y-6">
      {/* Stats Cards - Horizontal Layout */}
      <div className="flex flex-row gap-4 overflow-x-auto pb-2">
        <div className="bg-white rounded-lg border border-border p-4 flex-1 min-w-[150px]">
          <div className="text-muted-foreground text-sm">Total Incidents</div>
          <div className="text-foreground mt-1 text-2xl font-semibold">{stats.total}</div>
        </div>
        <div className="bg-red-50 rounded-lg border border-red-200 p-4 flex-1 min-w-[150px]">
          <div className="text-red-700 text-sm">Critical</div>
          <div className="text-red-900 mt-1 text-2xl font-semibold">{stats.critical}</div>
        </div>
        <div className="bg-yellow-50 rounded-lg border border-yellow-200 p-4 flex-1 min-w-[150px]">
          <div className="text-yellow-700 text-sm">Open</div>
          <div className="text-yellow-900 mt-1 text-2xl font-semibold">{stats.open}</div>
        </div>
        <div className="bg-green-50 rounded-lg border border-green-200 p-4 flex-1 min-w-[150px]">
          <div className="text-green-700 text-sm">Resolved</div>
          <div className="text-green-900 mt-1 text-2xl font-semibold">{stats.resolved}</div>
        </div>
      </div>

      {/* Alert Banner for Critical Incidents */}
      {stats.critical > 0 && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <ShieldAlert className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div className="flex-1">
              <h3 className="text-red-900">Critical Security Alert</h3>
              <p className="text-red-700 text-sm mt-1">
                {stats.critical} critical {stats.critical === 1 ? 'incident' : 'incidents'} detected. Immediate action required.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Main Table */}
      <div className="bg-white rounded-lg border border-border">
        <div className="px-6 py-4 border-b border-border">
          <h2 className="text-foreground">Attack Prevention & Incident Response</h2>
          <p className="text-muted-foreground mt-1 text-sm">
            Real-time security threat monitoring and incident management
          </p>
        </div>

        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Incident ID</TableHead>
                <TableHead>Type of Attack</TableHead>
                <TableHead>Threat Level</TableHead>
                <TableHead>Target Resource</TableHead>
                <TableHead>Source IP</TableHead>
                <TableHead>Attempts</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Detected At</TableHead>
                <TableHead className="text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {incidents.map((incident) => (
                <TableRow 
                  key={incident.id} 
                  className={`hover:bg-muted/30 ${
                    incident.threatLevel === 'critical' ? 'bg-red-50/30' : ''
                  }`}
                >
                  <TableCell>
                    <div className="flex items-center gap-2">
                      {incident.threatLevel === 'critical' && (
                        <Activity className="w-3.5 h-3.5 text-red-600 animate-pulse" />
                      )}
                      <span className="text-foreground">{incident.id}</span>
                    </div>
                  </TableCell>
                  <TableCell>
                    <Badge variant="outline" className="text-foreground">
                      {getAttackTypeLabel(incident.attackType)}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    {incident.threatLevel === 'critical' && (
                      <Badge className="bg-red-100 text-red-800 border-red-300 hover:bg-red-100">
                        <ShieldAlert className="w-3 h-3 mr-1" />
                        Critical
                      </Badge>
                    )}
                    {incident.threatLevel === 'high' && (
                      <Badge className="bg-red-50 text-red-700 border-red-200 hover:bg-red-50">
                        High
                      </Badge>
                    )}
                    {incident.threatLevel === 'medium' && (
                      <Badge className="bg-yellow-50 text-yellow-700 border-yellow-200 hover:bg-yellow-50">
                        Medium
                      </Badge>
                    )}
                    {incident.threatLevel === 'low' && (
                      <Badge className="bg-green-50 text-green-700 border-green-200 hover:bg-green-50">
                        Low
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell>
                    <span className="text-foreground text-sm font-mono">{incident.targetResource}</span>
                  </TableCell>
                  <TableCell>
                    <span className="text-muted-foreground text-sm font-mono">{incident.sourceIp}</span>
                  </TableCell>
                  <TableCell>
                    <Badge variant="outline" className="text-foreground">
                      {incident.attempts.toLocaleString()}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    {incident.resolutionStatus === 'open' && (
                      <Badge className="bg-red-50 text-red-700 border-red-200 hover:bg-red-50">
                        Open
                      </Badge>
                    )}
                    {incident.resolutionStatus === 'investigating' && (
                      <Badge className="bg-yellow-50 text-yellow-700 border-yellow-200 hover:bg-yellow-50">
                        Investigating
                      </Badge>
                    )}
                    {incident.resolutionStatus === 'mitigated' && (
                      <Badge className="bg-blue-50 text-blue-700 border-blue-200 hover:bg-blue-50">
                        Mitigated
                      </Badge>
                    )}
                    {incident.resolutionStatus === 'resolved' && (
                      <Badge className="bg-green-50 text-green-700 border-green-200 hover:bg-green-50">
                        <CheckCircle className="w-3 h-3 mr-1" />
                        Resolved
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell>
                    <span className="text-muted-foreground text-sm">{incident.detectedAt}</span>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center justify-end gap-2">
                      {incident.resolutionStatus !== 'resolved' && (
                        <button
                          onClick={() => handleMarkResolved(incident.id)}
                          className="p-1.5 hover:bg-green-50 rounded transition-colors"
                          title="Mark as Resolved"
                        >
                          <CheckCircle className="w-4 h-4 text-green-600" />
                        </button>
                      )}
                      <button
                        className="p-1.5 hover:bg-blue-50 rounded transition-colors"
                        title="View Incident Details"
                      >
                        <Eye className="w-4 h-4 text-blue-600" />
                      </button>
                      {incident.threatLevel === 'critical' || incident.threatLevel === 'high' && (
                        <button
                          className="p-1.5 hover:bg-orange-50 rounded transition-colors"
                          title="Notify Security Team"
                        >
                          <Bell className="w-4 h-4 text-orange-600" />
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
