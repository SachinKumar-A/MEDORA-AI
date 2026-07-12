import React, { createContext, useContext, useState, useEffect, useCallback, useRef } from 'react';
import type { Patient, Doctor, Notification, AIRecommendation, RiskLevel, PatientStatus } from '../types';
import { apiFetch } from '../lib/api';

interface User {
  name: string;
  email: string;
  doctorId: string;
  hospitalId: string;
  hospitalName: string;
  specialty: string;
  role: string;   // display string, e.g. "DOCID001 · SRM Medical Hospital"
  avatar: string;
}

interface RegisterPayload {
  name: string;
  email: string;
  password: string;
  specialty: string;
  hospitalId: string;
}

interface Hospital {
  hospitalId: string;
  hospitalName: string;
}

interface QueueContextType {
  patients: Patient[];
  doctors: Doctor[];
  hospitals: Hospital[];
  notifications: Notification[];
  recommendations: AIRecommendation[];
  currentUser: User | null;
  activeAlert: Notification | null;
  login: (hospitalId: string, doctorId: string, password: string) => Promise<string | null>;
  register: (payload: RegisterPayload) => Promise<{ doctorId: string; hospitalName: string }>;
  logout: () => void;
  refreshWorkspace: () => Promise<void>;
  updateSeverity: (patientId: string, newScore: number) => void;
  assignDoctor: (patientId: string, doctorName: string | null) => void;
  updatePatientStatus: (patientId: string, status: PatientStatus) => void;
  addEmergencyAdmission: (patientData: Omit<Patient, 'id' | 'arrivalTime' | 'timeline' | 'estimatedWaitingTime' | 'riskLevel'>) => void;
  analyzeReport: (patientId: string, reportText: string) => Promise<{ severityScore: number; riskLevel: string; summary: string }>;
  saveNotes: (patientId: string, notes: string) => Promise<void>;
  triggerCodeBlue: (room: string) => void;
  dismissNotification: (id: string) => void;
  dismissActiveAlert: () => void;
  clearAllNotifications: () => void;
  muteAlerts: boolean;
  toggleMuteAlerts: () => void;
}

const QueueContext = createContext<QueueContextType | undefined>(undefined);

const getRiskWeight = (level: RiskLevel): number => {
  switch (level) {
    case 'Critical': return 4;
    case 'High': return 3;
    case 'Medium': return 2;
    case 'Low': return 1;
    default: return 0;
  }
};

const sortPatientQueue = (patientList: Patient[]): Patient[] => {
  return [...patientList].sort((a, b) => {
    if (a.status === 'Completed' && b.status !== 'Completed') return 1;
    if (a.status !== 'Completed' && b.status === 'Completed') return -1;

    if (a.status !== 'Completed' && b.status !== 'Completed') {
      const weightA = getRiskWeight(a.riskLevel);
      const weightB = getRiskWeight(b.riskLevel);
      if (weightB !== weightA) return weightB - weightA;
      return new Date(a.arrivalTime).getTime() - new Date(b.arrivalTime).getTime();
    }
    return new Date(b.arrivalTime).getTime() - new Date(a.arrivalTime).getTime();
  });
};

export const QueueProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [doctors, setDoctors] = useState<Doctor[]>([]);
  const [hospitals, setHospitals] = useState<Hospital[]>([]);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [recommendations, setRecommendations] = useState<AIRecommendation[]>([]);

  const [currentUser, setCurrentUser] = useState<User | null>(() => {
    const saved = localStorage.getItem('medora-doctor-user');
    return saved ? JSON.parse(saved) : null;
  });

  const [muteAlerts, setMuteAlerts] = useState<boolean>(() => {
    const saved = localStorage.getItem('mediflow-mute-alerts');
    return saved ? JSON.parse(saved) : false;
  });

  const [activeAlert, setActiveAlert] = useState<Notification | null>(null);
  const patientsRef = useRef<Patient[]>([]);
  patientsRef.current = patients;

  useEffect(() => {
    localStorage.setItem('mediflow-mute-alerts', JSON.stringify(muteAlerts));
  }, [muteAlerts]);

  // Fixed hospital list (needed pre-login for the selectors)
  useEffect(() => {
    apiFetch<{ hospitals: Hospital[] }>('/api/doctor-portal/hospitals')
      .then(d => setHospitals(d.hospitals))
      .catch(() => {});
  }, []);

  const toggleMuteAlerts = () => setMuteAlerts(prev => !prev);

  const playAlertTone = () => {
    if (muteAlerts) return;
    try {
      const AudioContext = window.AudioContext || (window as any).webkitAudioContext;
      if (!AudioContext) return;
      const context = new AudioContext();
      const oscillator = context.createOscillator();
      const gain = context.createGain();
      oscillator.type = 'sine';
      oscillator.frequency.setValueAtTime(880, context.currentTime);
      gain.gain.setValueAtTime(0.001, context.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.18, context.currentTime + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, context.currentTime + 0.7);
      oscillator.connect(gain);
      gain.connect(context.destination);
      oscillator.start();
      oscillator.stop(context.currentTime + 0.7);
      oscillator.onended = () => context.close();
    } catch {
      // audio unavailable - ignore
    }
  };

  const createNotification = (
    title: string,
    description: string,
    type: 'Critical' | 'Warning' | 'Information',
    patientId?: string,
    patientName?: string
  ): Notification => {
    const newNotif: Notification = {
      id: `n-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      title,
      description,
      type,
      timestamp: new Date().toISOString(),
      read: false,
      patientId,
      patientName
    };
    setNotifications(prev => [newNotif, ...prev]);
    if (type === 'Critical') {
      setActiveAlert(newNotif);
      playAlertTone();
    }
    return newNotif;
  };

  // ── Server workspace sync ────────────────────────────────────────
  const hasLoadedRef = useRef(false);

  const refreshWorkspace = useCallback(async () => {
    const data = await apiFetch<{
      currentUser: User & { role?: string };
      patients: Patient[];
      doctors: Doctor[];
      recommendations: AIRecommendation[];
    }>('/api/doctor-portal/workspace');

    // Automatic emergency alerting: diff incoming queue against what this
    // session already knows. Changes made in THIS session were applied to
    // local state immediately, so anything "new" here came from another
    // doctor/nurse of the same hospital.
    //
    // RULE: admission alone never raises the emergency alert - only a
    // REPORT-assessed intensity does (hasReport). Un-reported changes get a
    // quiet informational entry instead.
    if (hasLoadedRef.current) {
      const known = new Map(patientsRef.current.map(p => [p.id, p]));
      for (const incoming of data.patients) {
        if (incoming.status === 'Completed') continue;
        const prev = known.get(incoming.id);
        const severe = incoming.riskLevel === 'Critical' || incoming.riskLevel === 'High';

        if (!prev) {
          if (incoming.hasReport && severe) {
            // Admitted WITH an assessed report of high intensity -> real alert
            createNotification(
              incoming.riskLevel === 'Critical' ? '🚨 Emergency Case (Report-Assessed)' : '⚠️ High-Severity Case (Report-Assessed)',
              `${incoming.name} (${incoming.id}) — ${incoming.disease}. Report intensity ${incoming.severityScore} (${incoming.riskLevel}). Queue re-ranked.`,
              incoming.riskLevel === 'Critical' ? 'Critical' : 'Warning',
              incoming.id, incoming.name);
          } else {
            // Plain admission -> quiet log only, no alarm
            createNotification(
              '🩺 New Admission',
              `${incoming.name} (${incoming.id}) admitted with ${incoming.disease}${incoming.hasReport ? '' : ' — awaiting report for emergency assessment'}.`,
              'Information', incoming.id, incoming.name);
          }
        } else if (!prev.hasReport && incoming.hasReport) {
          // THE key moment: the report came in and was AI-assessed
          if (severe) {
            createNotification(
              incoming.riskLevel === 'Critical' ? '🚨 Report Analyzed — CRITICAL Intensity' : '⚠️ Report Analyzed — High Intensity',
              `${incoming.name} (${incoming.id}) report assessed at severity ${incoming.severityScore} (${incoming.riskLevel}). Immediate attention required.`,
              incoming.riskLevel === 'Critical' ? 'Critical' : 'Warning',
              incoming.id, incoming.name);
          } else {
            createNotification(
              'ℹ️ Report Analyzed',
              `${incoming.name} (${incoming.id}) report assessed at severity ${incoming.severityScore} (${incoming.riskLevel}).`,
              'Information', incoming.id, incoming.name);
          }
        } else if (incoming.severityScore > prev.severityScore && incoming.riskLevel !== prev.riskLevel) {
          // Escalation: full alert only when backed by an assessed report
          if (incoming.hasReport && severe) {
            createNotification(
              incoming.riskLevel === 'Critical' ? '🚨 Patient Escalated to Critical' : '⚠️ Patient Severity Escalated',
              `${incoming.name} (${incoming.id}) escalated ${prev.riskLevel} → ${incoming.riskLevel} (severity ${incoming.severityScore}).`,
              incoming.riskLevel === 'Critical' ? 'Critical' : 'Warning',
              incoming.id, incoming.name);
          } else {
            createNotification(
              'ℹ️ Severity Updated',
              `${incoming.name} (${incoming.id}) severity updated to ${incoming.severityScore} (${incoming.riskLevel}).`,
              'Information', incoming.id, incoming.name);
          }
        }
      }
    }
    hasLoadedRef.current = true;

    const user: User = {
      ...data.currentUser,
      role: `${data.currentUser.doctorId} · ${data.currentUser.hospitalName}`,
    };
    setCurrentUser(user);
    localStorage.setItem('medora-doctor-user', JSON.stringify(user));
    setPatients(sortPatientQueue(data.patients));
    setDoctors(data.doctors);
    setRecommendations(data.recommendations);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Load workspace on mount if a session user exists; poll every 15s so
  // admissions/escalations from other doctors of the same hospital raise
  // alerts here automatically.
  useEffect(() => {
    if (!currentUser) return;
    hasLoadedRef.current = false;
    refreshWorkspace().catch(() => {
      // Server session expired - force re-login
      setCurrentUser(null);
      localStorage.removeItem('medora-doctor-user');
    });
    const interval = setInterval(() => {
      refreshWorkspace().catch(() => {});
    }, 15000);
    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentUser?.doctorId]);

  // ── Auth ─────────────────────────────────────────────────────────
  const login = async (hospitalId: string, doctorId: string, password: string): Promise<string | null> => {
    try {
      const data = await apiFetch<{ user: User }>('/api/doctor-portal/login', {
        method: 'POST',
        body: { hospitalId, doctorId, password },
      });
      const user: User = { ...data.user, role: `${data.user.doctorId} · ${data.user.hospitalName}` };
      setCurrentUser(user);
      localStorage.setItem('medora-doctor-user', JSON.stringify(user));
      return null;
    } catch (err: any) {
      return err.message || 'Login failed';
    }
  };

  const register = async (payload: RegisterPayload) => {
    return apiFetch<{ doctorId: string; hospitalName: string }>('/api/doctor-portal/register', {
      method: 'POST',
      body: payload,
    });
  };

  const logout = () => {
    apiFetch('/api/doctor-portal/logout', { method: 'POST' }).catch(() => {});
    setCurrentUser(null);
    setPatients([]);
    setDoctors([]);
    setRecommendations([]);
    localStorage.removeItem('medora-doctor-user');
  };

  // Applies a server-updated patient into local state (keeps queue sorted).
  const applyPatient = (updated: Patient) => {
    setPatients(prev => {
      const exists = prev.some(p => p.id === updated.id);
      const next = exists ? prev.map(p => (p.id === updated.id ? updated : p)) : [updated, ...prev];
      return sortPatientQueue(next);
    });
  };

  // ── Queue mutations (server is source of truth) ─────────────────
  const updateSeverity = (patientId: string, newScore: number) => {
    const oldPatient = patientsRef.current.find(p => p.id === patientId);
    apiFetch<{ patient: Patient }>('/api/doctor-portal/queue/severity', {
      method: 'POST',
      body: { patientRef: patientId, score: newScore },
    }).then(({ patient }) => {
      applyPatient(patient);
      if (oldPatient && oldPatient.riskLevel !== patient.riskLevel) {
        if (patient.riskLevel === 'Critical') {
          createNotification('🚨 Critical Alert',
            `Patient ${patient.name} (${patientId}) severity increased to ${newScore} (${oldPatient.riskLevel} → Critical). Queue updated.`,
            'Critical', patientId, patient.name);
        } else if (newScore > oldPatient.severityScore) {
          createNotification('⚠️ Patient Severity Escalated',
            `Patient ${patient.name} (${patientId}) severity updated from ${oldPatient.riskLevel} to ${patient.riskLevel}.`,
            'Warning', patientId, patient.name);
        } else {
          createNotification('ℹ️ Patient Severity Decreased',
            `Patient ${patient.name} (${patientId}) severity adjusted down to ${patient.riskLevel}.`,
            'Information', patientId, patient.name);
        }
      }
    }).catch(err => {
      createNotification('Update failed', err.message, 'Warning', patientId);
    });
  };

  const assignDoctor = (patientId: string, doctorName: string | null) => {
    apiFetch<{ patient: Patient }>('/api/doctor-portal/queue/assign', {
      method: 'POST',
      body: { patientRef: patientId, doctorName },
    }).then(({ patient }) => {
      applyPatient(patient);
      // Recompute doctor workloads from the queue
      refreshWorkspace().catch(() => {});
      createNotification(
        doctorName ? 'Doctor Assigned' : 'Doctor Unassigned',
        doctorName
          ? `${doctorName} has been assigned to ${patient.name} (${patientId}).`
          : `Doctor assignment removed for ${patient.name} (${patientId}).`,
        'Information', patientId, patient.name);
    }).catch(err => {
      createNotification('Assignment failed', err.message, 'Warning', patientId);
    });
  };

  const updatePatientStatus = (patientId: string, status: PatientStatus) => {
    apiFetch<{ patient: Patient }>('/api/doctor-portal/queue/status', {
      method: 'POST',
      body: { patientRef: patientId, status },
    }).then(({ patient }) => {
      applyPatient(patient);
      if (status === 'Completed') refreshWorkspace().catch(() => {});
      createNotification(
        status === 'Completed' ? 'Treatment Completed' : 'Status Updated',
        status === 'Completed'
          ? `Treatment successfully completed for ${patient.name} (${patientId}). Patient cleared for discharge.`
          : `${patient.name} (${patientId}) status changed to ${status}.`,
        'Information', patientId, patient.name);
    }).catch(err => {
      createNotification('Status update failed', err.message, 'Warning', patientId);
    });
  };

  const addEmergencyAdmission = (patientData: Omit<Patient, 'id' | 'arrivalTime' | 'timeline' | 'estimatedWaitingTime' | 'riskLevel'>) => {
    apiFetch<{ patient: Patient }>('/api/doctor-portal/queue/admit', {
      method: 'POST',
      body: {
        name: patientData.name,
        age: patientData.age,
        gender: patientData.gender,
        disease: patientData.disease,
        symptoms: patientData.symptoms,
        severityScore: patientData.severityScore,
        vitals: patientData.vitals,
        medicalHistory: patientData.medicalHistory,
        notes: patientData.notes,
        emergencyContact: patientData.emergencyContact,
      },
    }).then(({ patient }) => {
      applyPatient(patient);
      createNotification(
        '🚨 New Emergency Admission',
        `Patient ${patient.name} (${patient.id}) admitted with ${patient.riskLevel} severity (${patient.disease}).`,
        patient.riskLevel === 'Critical' ? 'Critical' : 'Warning',
        patient.id, patient.name);
    }).catch(err => {
      createNotification('Admission failed', err.message, 'Warning');
    });
  };

  const analyzeReport = async (patientId: string, reportText: string) => {
    const data = await apiFetch<{ patient: Patient; triage: { severityScore: number; riskLevel: string; summary: string } }>(
      '/api/doctor-portal/queue/report',
      { method: 'POST', body: { patientRef: patientId, reportText } },
    );
    applyPatient(data.patient);
    const { severityScore, riskLevel, summary } = data.triage;
    const severe = riskLevel === 'Critical' || riskLevel === 'High';
    createNotification(
      severe
        ? (riskLevel === 'Critical' ? '🚨 Report Analyzed — CRITICAL Intensity' : '⚠️ Report Analyzed — High Intensity')
        : 'ℹ️ Report Analyzed',
      `${data.patient.name} (${patientId}) report assessed at severity ${severityScore} (${riskLevel}).${summary ? ' ' + summary : ''}`,
      riskLevel === 'Critical' ? 'Critical' : severe ? 'Warning' : 'Information',
      patientId, data.patient.name);
    return data.triage;
  };

  const saveNotes = async (patientId: string, notes: string) => {
    const data = await apiFetch<{ patient: Patient }>('/api/doctor-portal/queue/notes', {
      method: 'POST',
      body: { patientRef: patientId, notes },
    });
    applyPatient(data.patient);
  };

  const triggerCodeBlue = (room: string) => {
    createNotification(
      '🚨 CODE BLUE INITIATED',
      `Medical emergency team requested in Room ${room} immediately. All available staff respond.`,
      'Critical');
  };

  const dismissNotification = (id: string) => {
    setNotifications(prev => prev.map(n => n.id === id ? { ...n, read: true } : n));
  };

  const clearAllNotifications = () => setNotifications([]);
  const dismissActiveAlert = () => setActiveAlert(null);

  return (
    <QueueContext.Provider value={{
      patients,
      doctors,
      hospitals,
      notifications,
      recommendations,
      currentUser,
      activeAlert,
      login,
      register,
      logout,
      refreshWorkspace,
      updateSeverity,
      assignDoctor,
      updatePatientStatus,
      addEmergencyAdmission,
      analyzeReport,
      saveNotes,
      triggerCodeBlue,
      dismissNotification,
      dismissActiveAlert,
      clearAllNotifications,
      muteAlerts,
      toggleMuteAlerts
    }}>
      {children}
    </QueueContext.Provider>
  );
};

export const useQueue = () => {
  const context = useContext(QueueContext);
  if (!context) throw new Error('useQueue must be used within a QueueProvider');
  return context;
};
