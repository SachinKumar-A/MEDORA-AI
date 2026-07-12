import React, { useState } from 'react';
import { useQueue } from '../context/QueueContext';
import { DashboardLayout } from '../components/DashboardLayout';
import { AlertBanner } from '../components/AlertBanner';
import { CriticalPopup } from '../components/CriticalPopup';
import { CriticalToast } from '../components/CriticalToast';
import { FloatingFAB } from '../components/FloatingFAB';
import { MedBotAssistant } from '../components/MedBotAssistant';
import { PatientDetailsDrawer } from '../components/PatientDetailsDrawer';

// Subviews
import { WorkspaceDashboard } from '../components/dashboard/WorkspaceDashboard';
import { WorkspaceQueue } from '../components/dashboard/WorkspaceQueue';
import { WorkspaceSearch } from '../components/dashboard/WorkspaceSearch';
import { WorkspaceAnalytics } from '../components/dashboard/WorkspaceAnalytics';
import { WorkspaceNotifications } from '../components/dashboard/WorkspaceNotifications';
import { WorkspaceSettings } from '../components/dashboard/WorkspaceSettings';

export const Dashboard: React.FC = () => {
  const { activeAlert, dismissActiveAlert, patients } = useQueue();
  const [activeTab, setActiveTab] = useState<string>('dashboard');
  const [selectedPatientId, setSelectedPatientId] = useState<string | null>(null);
  const [toastAlert, setToastAlert] = useState<typeof activeAlert | null>(null);

  const handleViewPatient = (patientId: string) => {
    setSelectedPatientId(patientId);
  };

  React.useEffect(() => {
    if (!activeAlert) return;
    setToastAlert(activeAlert);
    const timeout = window.setTimeout(() => setToastAlert(null), 9000);
    return () => window.clearTimeout(timeout);
  }, [activeAlert]);

  const renderActiveSubview = () => {
    switch (activeTab) {
      case 'queue':
        return <WorkspaceQueue onViewPatient={handleViewPatient} />;
      case 'search':
        return <WorkspaceSearch onViewPatient={handleViewPatient} />;
      case 'analytics':
        return <WorkspaceAnalytics />;
      case 'notifications':
        return <WorkspaceNotifications onViewPatient={handleViewPatient} />;
      case 'settings':
        return <WorkspaceSettings />;
      case 'dashboard':
      default:
        return (
          <WorkspaceDashboard
            onViewPatient={handleViewPatient}
            onNavigateToQueue={() => setActiveTab('queue')}
          />
        );
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-light-bg dark:bg-dark-bg transition-colors duration-300">
      
      {/* Top Alert Banner for critical notifications */}
      <AlertBanner onViewPatient={handleViewPatient} />

      {/* Main Layout containing header, sidebar and viewport */}
      <DashboardLayout
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        onViewPatient={handleViewPatient}
      >
        {renderActiveSubview()}
      </DashboardLayout>

      {/* Speed Dial Floating Action button */}
      <FloatingFAB />
      <MedBotAssistant />

      <CriticalToast
        notification={toastAlert}
        patient={toastAlert ? patients.find(p => p.id === toastAlert.patientId) ?? null : null}
        onClose={() => setToastAlert(null)}
      />

      <CriticalPopup
        notification={activeAlert}
        patient={activeAlert ? patients.find(p => p.id === activeAlert.patientId) ?? null : null}
        onViewPatient={handleViewPatient}
        onAcknowledge={() => {
          dismissActiveAlert();
          setToastAlert(null);
        }}
      />

      {/* Sliding Patient Details Drawer */}
      <PatientDetailsDrawer
        patientId={selectedPatientId}
        isOpen={selectedPatientId !== null}
        onClose={() => setSelectedPatientId(null)}
      />

    </div>
  );
};
export default Dashboard;
