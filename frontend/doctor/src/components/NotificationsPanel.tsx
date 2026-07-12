import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Bell, Check, Trash2, ShieldAlert, AlertTriangle, Info } from 'lucide-react';
import { useQueue } from '../context/QueueContext';
import { Badge } from './ui/Badge';

interface NotificationsPanelProps {
  isOpen: boolean;
  onClose: () => void;
  onViewPatient: (patientId: string) => void;
}

export const NotificationsPanel: React.FC<NotificationsPanelProps> = ({
  isOpen,
  onClose,
  onViewPatient,
}) => {
  const { notifications, dismissNotification, clearAllNotifications } = useQueue();

  const getIcon = (type: string) => {
    switch (type) {
      case 'Critical':
        return <ShieldAlert className="text-critical shrink-0 h-5 w-5 animate-pulse" />;
      case 'Warning':
        return <AlertTriangle className="text-warning shrink-0 h-5 w-5" />;
      default:
        return <Info className="text-primary shrink-0 h-5 w-5" />;
    }
  };

  const getBg = (type: string, read: boolean) => {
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
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-50 flex justify-end">
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-slate-900/60 dark:bg-black/85 backdrop-blur-sm"
          />

          {/* Panel Container */}
          <motion.div
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            transition={{ type: 'tween', duration: 0.35, ease: [0.16, 1, 0.3, 1] }}
            className="relative w-full max-w-md h-full bg-light-card dark:bg-dark-card border-l border-light-border dark:border-dark-border shadow-2xl flex flex-col z-10"
          >
            {/* Header */}
            <div className="flex items-center justify-between px-6 py-5 border-b border-light-border dark:border-dark-border">
              <div className="flex items-center gap-2">
                <Bell size={20} className="text-primary" />
                <h2 className="text-lg font-bold text-light-text dark:text-dark-text">Notification Center</h2>
                {notifications.filter(n => !n.read).length > 0 && (
                  <Badge variant="critical" pulse>
                    {notifications.filter(n => !n.read).length} New
                  </Badge>
                )}
              </div>
              <div className="flex items-center gap-2">
                {notifications.length > 0 && (
                  <button
                    onClick={clearAllNotifications}
                    className="p-2 rounded-xl text-light-muted dark:text-dark-muted hover:text-critical dark:hover:text-critical hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
                    title="Clear All Notifications"
                  >
                    <Trash2 size={16} />
                  </button>
                )}
                <button
                  onClick={onClose}
                  className="px-3 py-1.5 rounded-xl border border-light-border dark:border-dark-border text-xs font-semibold hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors text-light-text dark:text-dark-text"
                >
                  Close
                </button>
              </div>
            </div>

            {/* List */}
            <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-slate-50/40 dark:bg-slate-950/20">
              <AnimatePresence initial={false}>
                {notifications.length === 0 ? (
                  <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="h-full flex flex-col items-center justify-center p-8 text-center"
                  >
                    <Bell size={40} className="text-slate-300 dark:text-slate-700 mb-3" />
                    <h3 className="text-sm font-bold text-light-text dark:text-dark-text">All quiet</h3>
                    <p className="text-xs text-light-muted dark:text-dark-muted mt-1 max-w-xs">
                      No recent patient alerts, status changes, or doctor assignments logged.
                    </p>
                  </motion.div>
                ) : (
                  notifications.map((notif) => (
                    <motion.div
                      key={notif.id}
                      layoutId={notif.id}
                      initial={{ opacity: 0, y: 10, scale: 0.95 }}
                      animate={{ opacity: 1, y: 0, scale: 1 }}
                      exit={{ opacity: 0, scale: 0.9 }}
                      transition={{ duration: 0.2 }}
                      className={`p-4 rounded-2xl border ${getBg(notif.type, notif.read)} shadow-sm transition-all duration-300 flex gap-3`}
                    >
                      {getIcon(notif.type)}

                      <div className="flex-1 min-w-0">
                        <div className="flex justify-between items-start">
                          <h4 className="text-xs font-bold text-light-text dark:text-dark-text tracking-wide truncate">
                            {notif.title}
                          </h4>
                          <span className="text-[10px] text-light-muted dark:text-dark-muted shrink-0 ml-2">
                            {new Date(notif.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                          </span>
                        </div>
                        <p className="text-xs text-light-muted dark:text-dark-muted mt-1 leading-normal break-words">
                          {notif.description}
                        </p>
                        
                        {notif.patientId && (
                          <button
                            onClick={() => {
                              onViewPatient(notif.patientId!);
                              onClose();
                            }}
                            className="mt-3 text-xs font-bold text-primary hover:underline flex items-center gap-1.5 focus:outline-none"
                          >
                            <span>Open Patient Chart</span>
                          </button>
                        )}
                      </div>

                      {!notif.read && (
                        <button
                          onClick={() => dismissNotification(notif.id)}
                          className="self-start p-1 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-800 text-light-muted dark:text-dark-muted hover:text-slate-900 transition-colors focus:outline-none"
                          title="Mark Read"
                        >
                          <Check size={14} />
                        </button>
                      )}
                    </motion.div>
                  ))
                )}
              </AnimatePresence>
            </div>

          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
};
