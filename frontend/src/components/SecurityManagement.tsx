import { useState } from 'react';
import { Shield } from 'lucide-react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { SecurityComplianceDashboard } from './security/SecurityComplianceDashboard';
import { PiiPrivacyProtection } from './security/PiiPrivacyProtection';
import { AuditLogs } from './security/AuditLogs';
import { AttackPrevention } from './security/AttackPrevention';

interface SecurityManagementProps {
  onLogout: () => void;
}

export function SecurityManagement({ onLogout }: SecurityManagementProps) {
  const [activeTab, setActiveTab] = useState('security');

  return (
    <div className="min-h-screen bg-[#fafafa]">
      {/* Header */}
      <header className="bg-white border-b border-border">
        <div className="px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-red-100 rounded-lg flex items-center justify-center">
                <Shield className="w-5 h-5 text-red-600" />
              </div>
              <div>
                <h1 className="text-foreground">Security Management</h1>
                <p className="text-muted-foreground mt-0.5 text-sm">
                  Security monitoring, compliance checks, and attack prevention
                </p>
              </div>
            </div>
            <button
              onClick={onLogout}
              className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="px-8 py-6">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="mb-6 bg-white border border-border">
            <TabsTrigger value="security">Security & Compliance</TabsTrigger>
            <TabsTrigger value="pii">PII & Data Privacy</TabsTrigger>
            <TabsTrigger value="audit">Audit Logs</TabsTrigger>
            <TabsTrigger value="attacks">Attack Prevention</TabsTrigger>
          </TabsList>

          <TabsContent value="security" className="mt-0">
            <SecurityComplianceDashboard />
          </TabsContent>

          <TabsContent value="pii" className="mt-0">
            <PiiPrivacyProtection />
          </TabsContent>

          <TabsContent value="audit" className="mt-0">
            <AuditLogs />
          </TabsContent>

          <TabsContent value="attacks" className="mt-0">
            <AttackPrevention />
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}
