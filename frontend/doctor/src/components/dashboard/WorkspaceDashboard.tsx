import React from 'react';
import { StatsGrid } from './StatsGrid';
import { QueueTimeline } from './QueueTimeline';
import { Recommendations } from './Recommendations';
import { useQueue } from '../../context/QueueContext';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../ui/Card';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { ArrowRight, Activity, Clock } from 'lucide-react';

interface WorkspaceDashboardProps {
  onViewPatient: (patientId: string) => void;
  onNavigateToQueue: () => void;
}

export const WorkspaceDashboard: React.FC<WorkspaceDashboardProps> = ({
  onViewPatient,
  onNavigateToQueue,
}) => {
  const { patients } = useQueue();

  // Top 4 active waiting/in-treatment patients sorted by priority
  const topActivePatients = patients
    .filter(p => p.status !== 'Completed')
    .slice(0, 4);

  const emergencyCounts = {
    critical: patients.filter(p => p.riskLevel === 'Critical' && p.status !== 'Completed').length,
    high: patients.filter(p => p.riskLevel === 'High' && p.status !== 'Completed').length,
    medium: patients.filter(p => p.riskLevel === 'Medium' && p.status !== 'Completed').length,
    stable: patients.filter(p => p.riskLevel === 'Low' && p.status !== 'Completed').length,
  };

  const getSeverityBadgeColor = (level: string) => {
    switch (level) {
      case 'Critical': return 'critical';
      case 'High': return 'high';
      case 'Medium': return 'medium';
      default: return 'low';
    }
  };

  return (
    <div className="space-y-6">
      
      {/* Page Title & Intro */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-black tracking-tight text-light-text dark:text-dark-text">Clinical Workspace</h1>
          <p className="text-xs text-light-muted dark:text-dark-muted mt-1">
            Real-time automated patient triaging and emergency room load diagnostics.
          </p>
        </div>
      </div>

      {/* Emergency Status Card */}
      <div className={`rounded-3xl border p-5 ${emergencyCounts.critical > 0 ? 'border-critical/20 bg-critical/10 shadow-[0_0_20px_rgba(229,57,53,0.12)] animate-pulse-slow' : 'border-light-border bg-white dark:bg-dark-card'}`}>
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-[0.24em] text-critical">Emergency Status</p>
            <h2 className="mt-2 text-xl font-black text-light-text dark:text-dark-text">Critical response snapshot</h2>
            <p className="mt-1 text-sm text-light-muted dark:text-dark-muted max-w-xl">
              Live emergency patient counts and priority status for immediate clinical attention.
            </p>
          </div>
        </div>
        <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-3xl border border-critical/10 bg-critical/20 p-4">
            <p className="text-[10px] uppercase font-semibold tracking-[0.24em] text-critical">🚨 Critical Patients</p>
            <p className="mt-3 text-3xl font-black text-light-text dark:text-dark-text">{emergencyCounts.critical}</p>
          </div>
          <div className="rounded-3xl border border-warning/20 bg-warning/10 p-4">
            <p className="text-[10px] uppercase font-semibold tracking-[0.24em] text-warning">🟠 High Priority</p>
            <p className="mt-3 text-3xl font-black text-light-text dark:text-dark-text">{emergencyCounts.high}</p>
          </div>
          <div className="rounded-3xl border border-warning/20 bg-warning/10 p-4">
            <p className="text-[10px] uppercase font-semibold tracking-[0.24em] text-warning">🟡 Medium</p>
            <p className="mt-3 text-3xl font-black text-light-text dark:text-dark-text">{emergencyCounts.medium}</p>
          </div>
          <div className="rounded-3xl border border-success/20 bg-success/10 p-4">
            <p className="text-[10px] uppercase font-semibold tracking-[0.24em] text-success">🟢 Stable</p>
            <p className="mt-3 text-3xl font-black text-light-text dark:text-dark-text">{emergencyCounts.stable}</p>
          </div>
        </div>
      </div>

      {/* Grid Row 1: Statistics Cards */}
      <StatsGrid />

      {/* Grid Row 2: Charts and recommendations */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <QueueTimeline />
        <Recommendations onViewPatient={onViewPatient} />
      </div>

      {/* Grid Row 3: Mini High Priority Queue List */}
      <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
        <CardHeader className="flex flex-row items-center justify-between pb-0">
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-primary/10 text-primary">
              <Activity size={16} />
            </div>
            <div>
              <CardTitle>Top Priority Triage Queue</CardTitle>
              <CardDescription>Most critical patients awaiting immediate or ongoing clinical care</CardDescription>
            </div>
          </div>
          <Button variant="ghost" size="sm" onClick={onNavigateToQueue} className="text-xs font-bold flex items-center gap-1.5">
            <span>View Full Queue</span>
            <ArrowRight size={14} />
          </Button>
        </CardHeader>

        <CardContent className="mt-6">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-light-border dark:border-dark-border text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider">
                  <th className="pb-3 pl-4">Rank</th>
                  <th className="pb-3">Patient ID</th>
                  <th className="pb-3">Name</th>
                  <th className="pb-3">Complaint / Disease</th>
                  <th className="pb-3">Severity Score</th>
                  <th className="pb-3">Triage Badge</th>
                  <th className="pb-3">Arrival Time</th>
                  <th className="pb-3 text-right pr-4">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-light-border/40 dark:divide-dark-border/40 text-xs">
                {topActivePatients.length === 0 ? (
                  <tr>
                    <td colSpan={8} className="py-8 text-center text-light-muted">
                      No active patients in the triage queue.
                    </td>
                  </tr>
                ) : (
                  topActivePatients.map((pat, index) => (
                    <tr 
                      key={pat.id} 
                      className="hover:bg-slate-50/50 dark:hover:bg-dark-card/50 transition-colors group cursor-pointer"
                      onClick={() => onViewPatient(pat.id)}
                    >
                      <td className="py-3.5 pl-4 font-black text-slate-400">
                        #{index + 1}
                      </td>
                      <td className="py-3.5 font-semibold text-light-text dark:text-dark-text">
                        {pat.id}
                      </td>
                      <td className="py-3.5 font-bold text-light-text dark:text-dark-text flex items-center gap-2">
                        <img
                          src={pat.photoUrl}
                          alt={pat.name}
                          className="h-6 w-6 rounded-full object-cover border border-slate-200 dark:border-slate-800"
                        />
                        <span>{pat.name}</span>
                      </td>
                      <td className="py-3.5 font-semibold text-light-text dark:text-dark-text">
                        {pat.disease}
                      </td>
                      <td className="py-3.5">
                        <div className="flex items-center gap-2">
                          <div className="w-12 bg-slate-100 dark:bg-slate-800 h-1.5 rounded-full overflow-hidden">
                            <div 
                              className={`h-full rounded-full ${
                                pat.severityScore >= 80 ? 'bg-critical' : pat.severityScore >= 60 ? 'bg-warning' : pat.severityScore >= 30 ? 'bg-warning/80' : 'bg-success'
                              }`} 
                              style={{ width: `${pat.severityScore}%` }}
                            ></div>
                          </div>
                          <span className="font-bold text-light-text dark:text-dark-text">{pat.severityScore}</span>
                        </div>
                      </td>
                      <td className="py-3.5">
                        <Badge 
                          variant={getSeverityBadgeColor(pat.riskLevel)} 
                          pulse={pat.riskLevel === 'Critical'}
                        >
                          {pat.riskLevel}
                        </Badge>
                      </td>
                      <td className="py-3.5 text-light-muted dark:text-dark-muted font-medium">
                        {new Date(pat.arrivalTime).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </td>
                      <td className="py-3.5 text-right pr-4">
                        <Button 
                          variant="ghost" 
                          size="sm" 
                          onClick={(e) => {
                            e.stopPropagation();
                            onViewPatient(pat.id);
                          }}
                          className="text-xs font-bold text-primary group-hover:bg-primary group-hover:text-white transition-all rounded-lg"
                        >
                          Chart
                        </Button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

    </div>
  );
};
