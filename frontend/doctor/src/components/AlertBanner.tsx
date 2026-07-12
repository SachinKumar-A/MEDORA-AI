import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertCircle, ChevronRight, BellOff } from 'lucide-react';
import { useQueue } from '../context/QueueContext';

interface AlertBannerProps {
  onViewPatient: (patientId: string) => void;
}

export const AlertBanner: React.FC<AlertBannerProps> = ({ onViewPatient }) => {
  const { patients, activeAlert, muteAlerts, toggleMuteAlerts } = useQueue();
  const criticalPatients = patients.filter(p => p.riskLevel === 'Critical' && p.status !== 'Completed');
  const criticalCount = criticalPatients.length;
  const firstCritical = criticalPatients[0];

  return (
    <AnimatePresence>
      {criticalCount > 0 && (
        <motion.div
          initial={{ y: -60, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: -60, opacity: 0 }}
          transition={{ duration: 0.35, ease: 'easeOut' }}
          className="sticky top-0 z-50 bg-critical border-b border-critical/30 text-white overflow-hidden shadow-glow-critical"
        >
          <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div className="flex items-start gap-3 flex-1 min-w-0">
              <span className="mt-1 flex h-9 w-9 items-center justify-center rounded-2xl bg-critical/90 text-white text-lg animate-pulse">
                🚨
              </span>
              <div className="min-w-0">
                <p className="text-xs font-semibold uppercase tracking-[0.28em] text-critical/90">
                  Critical Patient Alert
                </p>
                <h2 className="mt-1 text-sm sm:text-base font-extrabold tracking-tight leading-tight">
                  {criticalCount} patient{criticalCount === 1 ? '' : 's'} require immediate medical attention.
                </h2>
                <p className="mt-1 text-[11px] text-critical/90 truncate">
                  {activeAlert?.patientName
                    ? `Latest: ${activeAlert.patientName} (${activeAlert.patientId}) — ${activeAlert.description}`
                    : `Urgent response needed for ${criticalCount} critical patient${criticalCount === 1 ? '' : 's'}.`}
                </p>
              </div>
            </div>

            <div className="flex flex-col gap-2 sm:flex-row items-start sm:items-center">
              {firstCritical?.id && (
                <button
                  onClick={() => onViewPatient(firstCritical.id)}
                  className="inline-flex items-center gap-2 rounded-full bg-white/90 px-4 py-2 text-xs font-bold text-critical shadow-sm transition hover:bg-white"
                >
                  <ChevronRight size={14} />
                  <span>View Critical Patient</span>
                </button>
              )}
              <button
                onClick={toggleMuteAlerts}
                className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-xs font-semibold text-white hover:bg-white/20 transition"
              >
                <BellOff size={14} />
                <span>{muteAlerts ? 'Unmute Alerts' : 'Mute Alerts'}</span>
              </button>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
