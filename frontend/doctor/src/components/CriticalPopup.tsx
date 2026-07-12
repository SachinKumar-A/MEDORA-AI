import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, AlertTriangle, Clock, Stethoscope, ShieldAlert, User } from 'lucide-react';
import type { Notification, Patient } from '../types';
import { Button } from './ui/Button';

interface CriticalPopupProps {
  notification: Notification | null;
  patient: Patient | null;
  onViewPatient: (patientId: string) => void;
  onAcknowledge: () => void;
}

export const CriticalPopup: React.FC<CriticalPopupProps> = ({ notification, patient, onViewPatient, onAcknowledge }) => {
  const isVisible = !!notification;
  const wardRoom = patient
    ? patient.status === 'Waiting'
      ? 'ER Triage' : patient.status === 'In Treatment'
      ? 'Treatment Suite' : 'Discharge'
    : 'Emergency Triage';

  return (
    <AnimatePresence>
      {isVisible && (
        <motion.div
          className="fixed inset-0 z-50 flex items-center justify-center p-4"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.2 }}
        >
          <motion.div
            className="absolute inset-0 bg-slate-950/80 backdrop-blur-sm"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          />

          <motion.div
            initial={{ y: 40, opacity: 0, scale: 0.96 }}
            animate={{ y: 0, opacity: 1, scale: 1 }}
            exit={{ y: 40, opacity: 0, scale: 0.96 }}
            transition={{ duration: 0.25, ease: 'easeOut' }}
            className="relative w-full max-w-2xl overflow-hidden rounded-[28px] border-2 border-critical bg-white p-6 shadow-[0_16px_80px_rgba(229,57,53,0.28)] dark:bg-dark-card"
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="inline-flex items-center gap-2 rounded-full bg-critical/10 px-3 py-1 text-xs font-bold uppercase tracking-[0.24em] text-critical">
                  <AlertTriangle size={14} /> EMERGENCY PATIENT
                </div>
                <h2 className="mt-4 text-2xl font-black text-light-text dark:text-dark-text">
                  {patient?.name || notification?.patientName || 'Unknown Patient'}
                </h2>
                <p className="mt-2 text-sm text-light-muted dark:text-dark-muted max-w-2xl">
                  Immediate attention required. This alert is surfaced because critical patient status was detected.
                </p>
              </div>
              <button
                onClick={onAcknowledge}
                className="rounded-full border border-critical/20 bg-critical/10 px-3 py-2 text-sm font-semibold text-critical hover:bg-critical/15 transition"
                aria-label="Acknowledge emergency alert"
              >
                <X size={16} />
              </button>
            </div>

            <div className="mt-6 grid gap-4 sm:grid-cols-2">
              <div className="rounded-3xl border border-critical/10 bg-critical/20 p-4">
                <div className="flex items-center gap-2 text-xs uppercase font-bold tracking-[0.24em] text-critical">
                  <ShieldAlert size={14} /> Severity Score
                </div>
                <p className="mt-3 text-4xl font-black text-light-text dark:text-dark-text">
                  {patient?.severityScore ?? '—'}
                </p>
              </div>
              <div className="rounded-3xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 p-4">
                <div className="flex items-center gap-2 text-xs uppercase font-bold tracking-[0.24em] text-slate-500 dark:text-slate-400">
                  <Clock size={14} /> Time Reported
                </div>
                <p className="mt-3 text-sm font-semibold text-light-text dark:text-dark-text">
                  {notification ? new Date(notification.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : 'Pending'}
                </p>
                <p className="mt-1 text-xs text-light-muted dark:text-dark-muted">
                  {new Date(notification?.timestamp ?? Date.now()).toLocaleDateString()}
                </p>
              </div>
            </div>

            <div className="mt-6 grid gap-4 sm:grid-cols-2">
              <div className="rounded-3xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 p-4">
                <div className="flex items-center gap-2 text-xs uppercase font-bold tracking-[0.24em] text-slate-500 dark:text-slate-400">
                  <User size={14} /> Age
                </div>
                <p className="mt-3 text-sm font-semibold text-light-text dark:text-dark-text">
                  {patient ? `${patient.age} years` : '—'}
                </p>
              </div>
              <div className="rounded-3xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 p-4">
                <div className="flex items-center gap-2 text-xs uppercase font-bold tracking-[0.24em] text-slate-500 dark:text-slate-400">
                  <Stethoscope size={14} /> Ward / Room
                </div>
                <p className="mt-3 text-sm font-semibold text-light-text dark:text-dark-text">
                  {wardRoom}
                </p>
              </div>
            </div>

            <div className="mt-6 rounded-3xl border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-950 p-4">
              <div className="flex items-center justify-between gap-3">
                <div>
                  <p className="text-xs uppercase tracking-[0.22em] text-slate-500 dark:text-slate-400 font-bold">Symptoms</p>
                  <p className="mt-2 text-sm text-light-text dark:text-dark-text leading-relaxed">
                    {patient?.symptoms.join(', ') || notification?.description}
                  </p>
                </div>
                <div className="text-xs font-semibold text-slate-500 dark:text-slate-400">
                  {patient?.assignedDoctor ? `Dr. ${patient.assignedDoctor}` : 'No doctor assigned'}
                </div>
              </div>
            </div>

            <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:justify-end">
              <Button
                variant="secondary"
                onClick={() => notification?.patientId && onViewPatient(notification.patientId)}
                className="w-full sm:w-auto"
              >
                View Patient
              </Button>
              <Button
                variant="critical"
                onClick={onAcknowledge}
                className="w-full sm:w-auto"
              >
                Acknowledge Alert
              </Button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
