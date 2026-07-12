import React from 'react';
import { motion } from 'framer-motion';
import { Clock, Activity, Flame, ShieldAlert, Sparkles, TrendingUp } from 'lucide-react';
import { useQueue } from '../../context/QueueContext';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../ui/Card';

export const QueueTimeline: React.FC = () => {
  const { patients } = useQueue();

  const activePatients = patients.filter(p => p.status !== 'Completed');
  const critical = activePatients.filter(p => p.riskLevel === 'Critical');
  const high = activePatients.filter(p => p.riskLevel === 'High');
  const medium = activePatients.filter(p => p.riskLevel === 'Medium');
  const low = activePatients.filter(p => p.riskLevel === 'Low');

  const totalActive = activePatients.length || 1;

  // Calculate average waiting time for waiting patients
  const waitingPatients = patients.filter(p => p.status === 'Waiting');
  const totalWaitTime = waitingPatients.reduce((sum, p) => sum + p.estimatedWaitingTime, 0);
  const avgWaitingTime = waitingPatients.length ? Math.round(totalWaitTime / waitingPatients.length) : 0;

  // Compile a live feed of recent events across all active patients
  const recentEvents = activePatients
    .flatMap(p => p.timeline.map(t => ({ ...t, patientName: p.name, patientId: p.id })))
    .sort((a, b) => new Date(b.time).getTime() - new Date(a.time).getTime())
    .slice(0, 4);

  return (
    <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
      <CardHeader className="flex flex-row items-center gap-2 pb-0">
        <div className="p-1.5 rounded-lg bg-emerald-500/10 text-emerald-500">
          <Activity size={16} />
        </div>
        <div>
          <CardTitle>AI Queue & Triage Metrics</CardTitle>
          <CardDescription>Automated queue density diagnostics</CardDescription>
        </div>
      </CardHeader>

      <CardContent className="mt-6 space-y-6">
        
        {/* Core Wait Time & Alert Indicators */}
        <div className="grid grid-cols-2 gap-4">
          <div className="bg-slate-50 dark:bg-slate-900/30 border border-slate-200/50 dark:border-slate-800 p-4 rounded-2xl flex flex-col justify-between">
            <span className="text-[9px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Average Wait Time</span>
            <div className="flex items-center gap-2 mt-2">
              <Clock className="text-primary h-6 w-6 shrink-0" />
              <span className="text-xl font-black text-light-text dark:text-dark-text tracking-tight">
                {avgWaitingTime} <span className="text-xs font-semibold text-light-muted">MINS</span>
              </span>
            </div>
            <span className="text-[9px] text-emerald-500 font-semibold mt-2.5 flex items-center gap-1">
              <TrendingUp size={10} />
              <span>Down 8% from last hour</span>
            </span>
          </div>

          <div className="bg-slate-50 dark:bg-slate-900/30 border border-slate-200/50 dark:border-slate-800 p-4 rounded-2xl flex flex-col justify-between">
            <span className="text-[9px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Active Emergencies</span>
            <div className="flex items-center gap-2 mt-2">
              <Flame className="text-critical h-6 w-6 shrink-0 animate-bounce" />
              <span className="text-xl font-black text-light-text dark:text-dark-text tracking-tight">
                {critical.length} <span className="text-xs font-semibold text-light-muted">CASES</span>
              </span>
            </div>
            <span className="text-[9px] text-light-muted dark:text-dark-muted mt-2.5">
              {high.length} high priority waiting
            </span>
          </div>
        </div>

        {/* Severity Distribution Bars */}
        <div className="space-y-3">
          <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Severity Load Distribution</span>
          
          <div className="space-y-2">
            {[
              { label: 'Critical (P1)', count: critical.length, color: 'bg-critical', pct: (critical.length / totalActive) * 100 },
              { label: 'High (P2)', count: high.length, color: 'bg-warning', pct: (high.length / totalActive) * 100 },
              { label: 'Medium (P3)', count: medium.length, color: 'bg-warning/70', pct: (medium.length / totalActive) * 100 },
              { label: 'Low (P4)', count: low.length, color: 'bg-success', pct: (low.length / totalActive) * 100 },
            ].map((bar, idx) => (
              <div key={idx} className="space-y-1">
                <div className="flex justify-between items-center text-xs">
                  <span className="font-semibold text-light-text dark:text-dark-text">{bar.label}</span>
                  <span className="font-bold text-light-muted">{bar.count} patients</span>
                </div>
                <div className="h-1.5 w-full bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${Math.max(4, bar.pct)}%` }}
                    transition={{ duration: 0.8, ease: 'easeOut' }}
                    className={`h-full rounded-full ${bar.color}`}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Live Triage Activity Timeline Feed */}
        <div className="space-y-3 pt-2">
          <div className="flex items-center gap-1.5">
            <Sparkles size={13} className="text-primary animate-pulse" />
            <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider">Live Priority Updates</span>
          </div>
          <div className="space-y-2.5">
            {recentEvents.map((evt, idx) => (
              <div key={idx} className="flex gap-2.5 text-xs border-b border-light-border dark:border-dark-border/40 pb-2 last:border-0 last:pb-0">
                <div className="h-2 w-2 rounded-full bg-primary shrink-0 mt-1.5"></div>
                <div className="flex-1 min-w-0">
                  <span className="font-bold text-light-text dark:text-dark-text block truncate">
                    {evt.patientName} ({evt.patientId})
                  </span>
                  <span className="text-light-muted dark:text-dark-muted block mt-0.5 leading-relaxed text-[11px]">
                    {evt.event}
                  </span>
                </div>
                <span className="text-[9px] text-light-muted shrink-0">
                  {new Date(evt.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>
            ))}
          </div>
        </div>

      </CardContent>
    </Card>
  );
};
