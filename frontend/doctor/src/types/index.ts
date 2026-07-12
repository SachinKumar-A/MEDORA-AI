export type RiskLevel = 'Critical' | 'High' | 'Medium' | 'Low';
export type PatientStatus = 'Waiting' | 'In Treatment' | 'Completed';

export interface Vitals {
  bp: string;          // Blood Pressure (e.g. "120/80")
  heartRate: number;   // BPM
  temp: number;        // °F
  o2: number;          // SpO2 %
}

export interface EmergencyContact {
  name: string;
  relation: string;
  phone: string;
}

export interface TimelineEvent {
  id: string;
  time: string;
  event: string;
  type: 'status' | 'severity' | 'doctor' | 'admission' | 'completed';
}

export interface Patient {
  id: string;
  name: string;
  age: number;
  gender: 'Male' | 'Female' | 'Other';
  disease: string;
  symptoms: string[];
  severityScore: number; // 0 to 100
  riskLevel: RiskLevel;
  arrivalTime: string;   // ISO Date string
  estimatedWaitingTime: number; // in minutes
  assignedDoctor: string | null; // Doctor name or null
  status: PatientStatus;
  vitals: Vitals;
  medicalHistory: string[];
  timeline: TimelineEvent[];
  notes: string;
  emergencyContact: EmergencyContact;
  photoUrl: string;
  hasReport?: boolean; // true once a report has been AI-assessed - emergency alerts key off this
}

export interface Doctor {
  id: string;
  name: string;
  specialty: string;
  department: string;
  status: 'Available' | 'On Call' | 'In Surgery' | 'Offline';
  activePatients: number;
}

export interface Notification {
  id: string;
  title: string;
  patientId?: string;
  patientName?: string;
  description: string;
  type: 'Critical' | 'Warning' | 'Information';
  timestamp: string; // ISO string
  read: boolean;
}

export interface AIRecommendation {
  id: string;
  patientId: string;
  message: string;
  urgency: 'high' | 'medium' | 'low';
  type: 'immediate_treatment' | 'waiting_time_exceeded' | 'assign_doctor' | 'emergency_predicted';
  timestamp: string;
}
