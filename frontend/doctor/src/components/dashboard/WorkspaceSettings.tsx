import React from 'react';
import { useQueue } from '../../context/QueueContext';
import { useTheme } from '../../context/ThemeContext';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../ui/Card';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { User, Shield, Activity, Laptop, ToggleLeft, ToggleRight, Sparkles } from 'lucide-react';

export const WorkspaceSettings: React.FC = () => {
  const { currentUser, doctors } = useQueue();
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="space-y-6">
      
      {/* Title */}
      <div>
        <h1 className="text-2xl font-black tracking-tight text-light-text dark:text-dark-text">Workspace Settings</h1>
        <p className="text-xs text-light-muted dark:text-dark-muted mt-1">
          Manage clinical sessions, display preferences, and review active hospital staff rosters.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Profile Card & Session */}
        <div className="space-y-6 lg:col-span-2">
          
          <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
            <CardHeader>
              <CardTitle>Practitioner Profile</CardTitle>
              <CardDescription>Details of the currently logged-in medical practitioner</CardDescription>
            </CardHeader>
            <CardContent className="mt-4 space-y-4">
              <div className="flex items-center gap-4 p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/30 border border-slate-200/50 dark:border-slate-800">
                <img
                  src={currentUser?.avatar}
                  alt={currentUser?.name}
                  className="h-16 w-16 rounded-2xl object-cover border border-primary/20 shrink-0"
                />
                <div className="min-w-0">
                  <h3 className="text-base font-bold text-light-text dark:text-dark-text truncate">{currentUser?.name}</h3>
                  <span className="text-xs text-light-muted dark:text-dark-muted block mt-0.5">{currentUser?.email}</span>
                  <Badge variant="info" className="mt-2 text-[10px]">
                    Role: {currentUser?.role}
                  </Badge>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4 text-xs">
                <div className="p-3 border border-light-border dark:border-dark-border rounded-xl">
                  <span className="text-slate-400 block mb-0.5">Facility</span>
                  <span className="font-bold text-light-text dark:text-dark-text">St. Jude Medical Hospital</span>
                </div>
                <div className="p-3 border border-light-border dark:border-dark-border rounded-xl">
                  <span className="text-slate-400 block mb-0.5">Access Authorization</span>
                  <span className="font-bold text-light-text dark:text-dark-text">HIPAA Class-I Triage</span>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Display & Layout preferences */}
          <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
            <CardHeader>
              <CardTitle>Display Preferences</CardTitle>
              <CardDescription>Adjust font sizes, dark themes, and layout densities</CardDescription>
            </CardHeader>
            <CardContent className="mt-4 space-y-4">
              <div className="flex justify-between items-center p-3 border border-light-border dark:border-dark-border rounded-xl">
                <div className="flex items-center gap-3">
                  <Laptop className="text-light-muted" size={18} />
                  <div>
                    <span className="text-xs font-bold text-light-text dark:text-dark-text block">Workspace Color Mode</span>
                    <span className="text-[10px] text-light-muted block mt-0.5">Toggle between dark and light themes</span>
                  </div>
                </div>
                <Button variant="outline" size="sm" onClick={toggleTheme}>
                  {theme === 'dark' ? 'Switch to Light' : 'Switch to Dark'}
                </Button>
              </div>

              <div className="flex justify-between items-center p-3 border border-light-border dark:border-dark-border rounded-xl">
                <div className="flex items-center gap-3">
                  <Sparkles className="text-light-muted" size={18} />
                  <div>
                    <span className="text-xs font-bold text-light-text dark:text-dark-text block">AI Live Simulation</span>
                    <span className="text-[10px] text-light-muted block mt-0.5">Simulate live patient escalations every 30s</span>
                  </div>
                </div>
                <Badge variant="success" pulse className="h-fit">
                  Enabled
                </Badge>
              </div>
            </CardContent>
          </Card>

        </div>

        {/* Doctor / Staff Roster Sidebar */}
        <div className="space-y-6">
          
          <Card className="border border-light-border dark:border-dark-border h-full" hoverEffect={false}>
            <CardHeader>
              <CardTitle>Staff Attendance Roster</CardTitle>
              <CardDescription>Active clinical practitioners and their specialties</CardDescription>
            </CardHeader>
            <CardContent className="mt-4 space-y-3">
              {doctors.map((doc) => (
                <div key={doc.id} className="p-3 border border-light-border dark:border-dark-border rounded-xl bg-slate-50/40 dark:bg-slate-900/10 flex items-center justify-between text-xs">
                  <div className="min-w-0">
                    <span className="font-bold text-light-text dark:text-dark-text block truncate">{doc.name}</span>
                    <span className="text-light-muted dark:text-dark-muted block mt-0.5 text-[10px]">{doc.specialty}</span>
                  </div>
                  <div className="text-right shrink-0">
                    <span className={`px-2 py-0.5 rounded-full text-[9px] font-bold border inline-block ${
                      doc.status === 'Available' 
                        ? 'bg-success/10 text-success border-success/20 dark:bg-success/20 dark:text-success/80' 
                        : doc.status === 'On Call'
                          ? 'bg-warning/10 text-warning border-warning/20 dark:bg-warning/20 dark:text-warning/80'
                          : 'bg-critical/10 text-critical border-critical/20 dark:bg-critical/20 dark:text-critical/80'
                    }`}>
                      {doc.status}
                    </span>
                    <span className="block text-[9px] text-light-muted mt-1">{doc.activePatients} patients</span>
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

        </div>

      </div>

    </div>
  );
};
