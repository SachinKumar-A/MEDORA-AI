import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertTriangle, Clock, ShieldAlert } from 'lucide-react';
import type { Notification, Patient } from '../types';

interface CriticalToastProps {
  notification: Notification | null;
  patient: Patient | null;
  onClose: () => void;
}

export const CriticalToast: React.FC<CriticalToastProps> = ({ notification, patient, onClose }) => {
  if (!notification) return null;
  const wardRoom = patient
    ? patient.status === 'Waiting'
      ? 'ER Triage'
      : patient.status === 'In Treatment'
      ? 'Treatment Suite'
      : 'Discharge'
    : 'Emergency Triage';

  return (
    <AnimatePresence>
      {notification && (
        <motion.div
          className="fixed right-4 top-4 z-50 w-full max-w-sm"
          initial={{ opacity: 0, x: 36 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: 36 }}
          transition={{ duration: 0.35, ease: 'easeOut' }}
        >
          <div className="rounded-3xl border border-critical/30 bg-white p-4 shadow-[0_18px_60px_rgba(229,57,53,0.16)] ring-1 ring-critical/10">
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-center gap-2">
                <span className="inline-flex h-9 w-9 items-center justify-center rounded-2xl bg-critical/10 text-critical">
                  🚨
                </span>
                <div>
                  <p className="text-xs font-bold uppercase tracking-[0.24em] text-critical">Emergency Alert</p>
                  <h3 className="mt-1 text-sm font-extrabold text-light-text dark:text-dark-text">
                    {patient?.name || notification.patientName || 'Critical Patient'}
                  </h3>
                </div>
              </div>
              <button onClick={onClose} className="text-critical hover:text-critical-hover text-sm font-bold">
                ×
              </button>
            </div>

            <div className="mt-4 grid gap-3 text-[12px] text-slate-600 dark:text-slate-300">
              <div className="flex items-center gap-2">
                <ShieldAlert size={14} className="text-critical" />
                <span>Priority: Critical</span>
              </div>
              <div className="flex items-center gap-2">
                <Clock size={14} className="text-critical" />
                <span>Time: {new Date(notification.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
              </div>
              <div className="flex items-center gap-2">
                <AlertTriangle size={14} className="text-critical" />
                <span>Ward/Room: {wardRoom}</span>
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
