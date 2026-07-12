import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Bell, ShieldAlert, AlertTriangle, Info, Check, Trash2 } from 'lucide-react';
import { useQueue } from '../../context/QueueContext';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../ui/Card';

interface WorkspaceNotificationsProps {
  onViewPatient: (patientId: string) => void;
}

export const WorkspaceNotifications: React.FC<WorkspaceNotificationsProps> = ({ onViewPatient }) => {
  const { notifications, dismissNotification, clearAllNotifications } = useQueue();
  const [filter, setFilter] = useState<'All' | 'Critical' | 'Warning' | 'Information'>('All');

  const filteredNotifs = notifications.filter(n => filter === 'All' || n.type === filter);

  const getIcon = (type: string) => {
    switch (type) {
      case 'Critical':
        return <ShieldAlert className="text-critical h-5 w-5 shrink-0 animate-pulse" />;
      case 'Warning':
        return <AlertTriangle className="text-warning h-5 w-5 shrink-0" />;
      default:
        return <Info className="text-primary h-5 w-5 shrink-0" />;
    }
  };

  const getCardBg = (type: string, read: boolean) => {
    if (read) return 'bg-white dark:bg-dark-card border-light-border dark:border-dark-border opacity-70';
    switch (type) {
      case 'Critical':
        return 'bg-critical/10 dark:bg-critical/20 border-critical/20 dark:border-critical/40 border-l-4 border-l-critical';
      case 'Warning':
        return 'bg-warning/10 dark:bg-warning/20 border-warning/20 dark:border-warning/40 border-l-4 border-l-warning';
      default:
        return 'bg-primary/10 dark:bg-primary/20 border-primary/20 dark:border-primary/40 border-l-4 border-l-primary';
    }
  };

  return (
    <div className="space-y-6">
      
      {/* Title */}
      <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-black tracking-tight text-light-text dark:text-dark-text">Notification Center</h1>
          <p className="text-xs text-light-muted dark:text-dark-muted mt-1">
            Historical audit logs of clinical alerts, code blue calls, and automated priority adjustments.
          </p>
        </div>
        {notifications.length > 0 && (
          <Button
            variant="outline"
            size="sm"
            onClick={clearAllNotifications}
            className="text-critical font-bold border-critical/20 hover:bg-critical/10 dark:hover:bg-critical/20 shrink-0 self-start sm:self-center"
          >
            <Trash2 size={14} className="mr-2" />
            <span>Clear Audit Log</span>
          </Button>
        )}
      </div>

      {/* Filter Tabs */}
      <div className="flex gap-2 border-b border-light-border dark:border-dark-border/40 pb-2">
        {['All', 'Critical', 'Warning', 'Information'].map((tab) => {
          const isActive = filter === tab;
          const count = tab === 'All' 
            ? notifications.length 
            : notifications.filter(n => n.type === tab).length;

          return (
            <button
              key={tab}
              onClick={() => setFilter(tab as any)}
              className={`px-3 py-1.5 text-xs font-bold rounded-lg border transition-all ${
                isActive 
                  ? 'bg-primary text-white border-primary shadow-sm' 
                  : 'bg-white dark:bg-dark-card border-light-border dark:border-dark-border text-light-muted hover:text-light-text dark:hover:text-dark-text'
              }`}
            >
              {tab} ({count})
            </button>
          );
        })}
      </div>

      {/* Alert Listings */}
      <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
        <CardContent className="p-4 space-y-4">
          <AnimatePresence initial={false}>
            {filteredNotifs.length === 0 ? (
              <div className="py-16 text-center">
                <Bell size={40} className="mx-auto text-slate-300 dark:text-slate-700 mb-3" />
                <h3 className="text-sm font-bold text-light-text">Logs are empty</h3>
                <p className="text-xs text-light-muted mt-1 max-w-sm mx-auto">
                  No notifications recorded matching this category. Critical warnings will automatically generate here when queue severities escalate.
                </p>
              </div>
            ) : (
              <div className="space-y-3">
                {filteredNotifs.map((notif) => (
                  <motion.div
                    key={notif.id}
                    layoutId={`notif-card-${notif.id}`}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, scale: 0.95 }}
                    className={`p-4 rounded-2xl border ${getCardBg(notif.type, notif.read)} shadow-sm flex items-start gap-4 transition-all duration-300`}
                  >
                    <div className="p-2 rounded-xl bg-white dark:bg-dark-card border border-slate-200/50 dark:border-slate-800 shadow-sm shrink-0">
                      {getIcon(notif.type)}
                    </div>

                    <div className="flex-1 min-w-0">
                      <div className="flex justify-between items-start">
                        <h4 className="text-sm font-bold text-light-text dark:text-dark-text">
                          {notif.title}
                        </h4>
                        <span className="text-xs text-light-muted dark:text-dark-muted font-medium">
                          {new Date(notif.timestamp).toLocaleString()}
                        </span>
                      </div>
                      <p className="text-xs text-light-muted dark:text-dark-muted mt-1.5 leading-relaxed">
                        {notif.description}
                      </p>

                      {notif.patientId && (
                        <button
                          onClick={() => onViewPatient(notif.patientId!)}
                          className="mt-3.5 px-3 py-1.5 border border-light-border dark:border-dark-border text-[10px] font-bold text-primary hover:bg-slate-50 dark:hover:bg-slate-800 rounded-lg focus:outline-none transition-colors"
                        >
                          Open Patient Chart
                        </button>
                      )}
                    </div>

                    {!notif.read && (
                      <button
                        onClick={() => dismissNotification(notif.id)}
                        className="p-1 rounded-lg border border-light-border dark:border-dark-border hover:bg-slate-100 dark:hover:bg-slate-800 text-light-muted hover:text-slate-900 transition-colors focus:outline-none self-start"
                        title="Mark Read"
                      >
                        <Check size={14} />
                      </button>
                    )}
                  </motion.div>
                ))}
              </div>
            )}
          </AnimatePresence>
        </CardContent>
      </Card>

    </div>
  );
};
