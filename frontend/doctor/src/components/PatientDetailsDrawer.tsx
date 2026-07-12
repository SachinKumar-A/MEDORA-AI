import React, { useState, useEffect } from 'react';
import { Heart, Activity, Thermometer, Droplet, User, Calendar, ShieldAlert, Check, Plus, Edit2, Clipboard } from 'lucide-react';
import { useQueue } from '../context/QueueContext';
import { Drawer } from './ui/Drawer';
import { Badge } from './ui/Badge';
import { Button } from './ui/Button';
import { Input } from './ui/Input';

interface PatientDetailsDrawerProps {
  patientId: string | null;
  isOpen: boolean;
  onClose: () => void;
}

export const PatientDetailsDrawer: React.FC<PatientDetailsDrawerProps> = ({
  patientId,
  isOpen,
  onClose,
}) => {
  const { patients, doctors, updateSeverity, assignDoctor, updatePatientStatus, analyzeReport, saveNotes } = useQueue();

  // Report analysis state (AI emergency assessment)
  const [reportText, setReportText] = useState('');
  const [analyzing, setAnalyzing] = useState(false);
  const [patient, setPatient] = useState<typeof patients[0] | null>(null);

  // Editing Note State
  const [isEditingNotes, setIsEditingNotes] = useState(false);
  const [noteText, setNoteText] = useState('');

  // Editing Severity State
  const [isEditingSeverity, setIsEditingSeverity] = useState(false);
  const [newSeverityScore, setNewSeverityScore] = useState(50);

  // Sync active patient
  useEffect(() => {
    if (patientId) {
      const activePatient = patients.find(p => p.id === patientId);
      if (activePatient) {
        setPatient(activePatient);
        setNoteText(activePatient.notes);
        setNewSeverityScore(activePatient.severityScore);
      }
    } else {
      setPatient(null);
    }
  }, [patientId, patients]);

  if (!patient) return null;

  const handleSaveNotes = async () => {
    // Persist notes server-side (adds a timeline entry and syncs all sessions).
    try {
      await saveNotes(patient.id, noteText);
      setIsEditingNotes(false);
    } catch {
      // error surfaced via context notification
    }
  };

  const handleUpdateSeverity = (e: React.FormEvent) => {
    e.preventDefault();
    updateSeverity(patient.id, Number(newSeverityScore));
    setIsEditingSeverity(false);
  };

  const getVitalsStatus = (name: string, val: any) => {
    if (name === 'hr') {
      return val < 60 || val > 100 ? 'text-critical font-bold' : 'text-success font-bold';
    }
    if (name === 'o2') {
      return val < 93 ? 'text-critical font-bold' : val < 95 ? 'text-warning font-bold' : 'text-success font-bold';
    }
    if (name === 'temp') {
      return val > 100.4 ? 'text-critical font-bold' : val < 96.8 ? 'text-warning font-bold' : 'text-success font-bold';
    }
    return 'text-light-text dark:text-dark-text';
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
    <Drawer
      isOpen={isOpen}
      onClose={onClose}
      title={`Patient Chart: ${patient.name}`}
      width="lg"
    >
      <div className="space-y-6 pb-12">
        
        {/* Profile Card Header */}
        <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-5 shadow-sm flex items-center gap-4">
          <img
            src={patient.photoUrl}
            alt={patient.name}
            className="h-16 w-16 rounded-2xl object-cover border border-slate-200 dark:border-slate-800 shrink-0"
          />
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h3 className="text-base font-bold text-light-text dark:text-dark-text truncate">{patient.name}</h3>
              <Badge variant={getSeverityBadgeColor(patient.riskLevel)} pulse={patient.riskLevel === 'Critical'}>
                {patient.riskLevel}
              </Badge>
            </div>
            <div className="flex items-center gap-3 text-xs text-light-muted dark:text-dark-muted mt-1">
              <span>ID: {patient.id}</span>
              <span>•</span>
              <span>{patient.age} y/o {patient.gender}</span>
            </div>
            <div className="text-xs text-primary font-bold mt-1.5 flex items-center gap-1">
              <Clipboard size={12} />
              <span>Admitted: {new Date(patient.arrivalTime).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} ({Math.round((Date.now() - new Date(patient.arrivalTime).getTime()) / 60000)}m ago)</span>
            </div>
          </div>
        </div>

        {/* Diagnosis Card */}
        <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-5 shadow-sm space-y-3">
          <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Admitting Diagnosis</span>
          <p className="text-sm font-bold text-light-text dark:text-dark-text">{patient.disease}</p>
          <div className="flex flex-wrap gap-1.5 pt-1">
            {patient.symptoms.map((symptom, idx) => (
              <span key={idx} className="text-xs px-2.5 py-1 bg-slate-100 dark:bg-slate-800 text-light-text dark:text-dark-text rounded-lg border border-slate-200/50 dark:border-slate-700/50">
                {symptom}
              </span>
            ))}
          </div>
        </div>

        {/* Clinical Vitals Grid */}
        <div className="grid grid-cols-2 gap-4">
          
          <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-4 shadow-sm flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-critical/10 dark:bg-critical/20 text-critical">
              <Heart className="h-5 w-5 animate-pulse" />
            </div>
            <div>
              <span className="text-[9px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Heart Rate</span>
              <span className={`text-sm ${getVitalsStatus('hr', patient.vitals.heartRate)}`}>
                {patient.vitals.heartRate} <span className="text-xs font-normal text-light-muted">BPM</span>
              </span>
            </div>
          </div>

          <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-4 shadow-sm flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-primary/10 dark:bg-primary/20 text-primary">
              <Activity className="h-5 w-5" />
            </div>
            <div>
              <span className="text-[9px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Blood Pressure</span>
              <span className="text-sm font-bold">
                {patient.vitals.bp} <span className="text-xs font-normal text-light-muted">mmHg</span>
              </span>
            </div>
          </div>

          <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-4 shadow-sm flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-warning/10 dark:bg-warning/20 text-warning">
              <Thermometer className="h-5 w-5" />
            </div>
            <div>
              <span className="text-[9px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Temperature</span>
              <span className={`text-sm ${getVitalsStatus('temp', patient.vitals.temp)}`}>
                {patient.vitals.temp} <span className="text-xs font-normal text-light-muted">°F</span>
              </span>
            </div>
          </div>

          <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-4 shadow-sm flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-success/10 dark:bg-success/20 text-success">
              <Droplet className="h-5 w-5" />
            </div>
            <div>
              <span className="text-[9px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Oxygen Level</span>
              <span className={`text-sm ${getVitalsStatus('o2', patient.vitals.o2)}`}>
                {patient.vitals.o2} <span className="text-xs font-normal text-light-muted">% SpO2</span>
              </span>
            </div>
          </div>

        </div>

        {/* Severity score editor slider */}
        <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-5 shadow-sm space-y-4">
          <div className="flex justify-between items-center">
            <div>
              <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Severity Score & Triage Level</span>
              <span className="text-xs text-light-muted">Triage priority is determined automatically by severity score.</span>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => setIsEditingSeverity(!isEditingSeverity)}
            >
              {isEditingSeverity ? 'Cancel' : 'Update Severity'}
            </Button>
          </div>

          {!isEditingSeverity ? (
            <div className="flex items-center gap-4 bg-slate-50 dark:bg-slate-900/40 p-4 rounded-xl">
              <div className={`h-12 w-12 rounded-full flex items-center justify-center text-white font-extrabold text-lg ${
                patient.severityScore >= 80 ? 'bg-critical' : patient.severityScore >= 60 ? 'bg-warning' : patient.severityScore >= 30 ? 'bg-warning/80' : 'bg-success'
              }`}>
                {patient.severityScore}
              </div>
              <div>
                <span className="text-xs font-bold text-light-text dark:text-dark-text block">
                  Priority Status: {patient.riskLevel} Severity
                </span>
                <span className="text-[10px] text-light-muted mt-0.5 block">
                  {patient.status === 'Completed' 
                    ? 'Treatment Completed' 
                    : patient.estimatedWaitingTime === 0 
                      ? 'Immediate Treatment Required' 
                      : `Est. Wait Time: ~${patient.estimatedWaitingTime} min`}
                </span>
              </div>
            </div>
          ) : (
            <form onSubmit={handleUpdateSeverity} className="space-y-4 pt-2">
              <div className="flex justify-between text-sm font-semibold">
                <span className="text-xs text-light-muted">Adjust slider to triage severity:</span>
                <span className="text-primary font-bold">{newSeverityScore} / 100</span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={newSeverityScore}
                onChange={e => setNewSeverityScore(Number(e.target.value))}
                className="w-full h-1.5 bg-slate-200 dark:bg-slate-700 rounded-lg appearance-none cursor-pointer accent-primary"
              />
              <div className="flex justify-between text-[10px] text-light-muted">
                <span>Low (0-29)</span>
                <span>Medium (30-59)</span>
                <span>High (60-79)</span>
                <span>Critical (80-100)</span>
              </div>
              <Button type="submit" size="sm" variant="primary" className="w-full">
                Apply Severity Score & Reorder Queue
              </Button>
            </form>
          )}
        </div>

        {/* Report Analysis (AI) - the emergency-alert trigger */}
        <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-5 shadow-sm space-y-3">
          <div className="flex justify-between items-center">
            <div>
              <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Patient Report — AI Emergency Assessment</span>
              <span className="text-xs text-light-muted">
                {patient.hasReport
                  ? 'A report has been assessed for this patient. Analyzing a new report re-scores intensity.'
                  : 'No report assessed yet — admission alone does not raise the emergency alert. Paste the report/scan findings to assess intensity.'}
              </span>
            </div>
            {patient.hasReport && (
              <span className="text-[10px] font-bold text-emerald-500 bg-emerald-500/10 border border-emerald-500/20 px-2 py-1 rounded-lg shrink-0">
                REPORT ASSESSED
              </span>
            )}
          </div>
          <textarea
            value={reportText}
            onChange={e => setReportText(e.target.value)}
            placeholder="Paste report / scan findings here... e.g. 'CT thorax: displaced rib fragment abutting pleura, small pneumothorax, SpO2 89%...'"
            rows={3}
            className="w-full text-xs p-3 rounded-xl border border-light-border dark:border-dark-border bg-slate-50 dark:bg-slate-900/40 text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary resize-y"
          />
          <Button
            size="sm"
            variant="primary"
            className="w-full"
            disabled={analyzing || !reportText.trim()}
            onClick={async () => {
              setAnalyzing(true);
              try {
                await analyzeReport(patient.id, reportText.trim());
                setReportText('');
              } catch {
                // error notification raised by context
              } finally {
                setAnalyzing(false);
              }
            }}
          >
            {analyzing ? 'AI analyzing report intensity…' : 'Analyze Report & Assess Emergency Intensity'}
          </Button>
        </div>

        {/* Doctor Assignment & Status Panel */}
        <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-5 shadow-sm space-y-4">
          <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Staff Allocation & Patient Status</span>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            
            <div className="flex flex-col gap-1.5">
              <label className="text-[10px] font-bold text-light-muted uppercase">Assigned Doctor</label>
              <select
                value={patient.assignedDoctor || ''}
                onChange={e => assignDoctor(patient.id, e.target.value || null)}
                className="w-full py-2 px-3 border border-light-border dark:border-dark-border rounded-xl bg-white dark:bg-dark-card text-xs text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary"
              >
                <option value="">Unassigned (Standby)</option>
                {doctors.map((doc) => (
                  <option key={doc.id} value={doc.name}>
                    {doc.name} ({doc.specialty})
                  </option>
                ))}
              </select>
            </div>

            <div className="flex flex-col gap-1.5">
              <label className="text-[10px] font-bold text-light-muted uppercase">Triage Status</label>
              <select
                value={patient.status}
                onChange={e => updatePatientStatus(patient.id, e.target.value as any)}
                className="w-full py-2 px-3 border border-light-border dark:border-dark-border rounded-xl bg-white dark:bg-dark-card text-xs text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary"
              >
                <option value="Waiting">Waiting</option>
                <option value="In Treatment">In Treatment</option>
                <option value="Completed">Completed</option>
              </select>
            </div>

          </div>

          {patient.status !== 'Completed' && (
            <Button
              variant="success"
              fullWidth
              size="md"
              onClick={() => {
                updatePatientStatus(patient.id, 'Completed');
                onClose();
              }}
              className="mt-2"
            >
              <Check size={16} className="mr-2" />
              <span>Complete Treatment & Discharge</span>
            </Button>
          )}

        </div>

        {/* Medical History */}
        <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-5 shadow-sm space-y-3">
          <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Clinical History</span>
          <ul className="space-y-1.5 text-xs text-light-text dark:text-dark-text">
            {patient.medicalHistory.map((item, idx) => (
              <li key={idx} className="flex items-center gap-2">
                <span className="h-1.5 w-1.5 rounded-full bg-slate-400"></span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Doctor clinical Notes */}
        <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-5 shadow-sm space-y-4">
          <div className="flex justify-between items-center">
            <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider">Clinical Notes</span>
            <Button
              variant="ghost"
              size="sm"
              className="h-8 text-xs font-bold"
              onClick={() => {
                if (isEditingNotes) handleSaveNotes();
                else setIsEditingNotes(true);
              }}
            >
              {isEditingNotes ? 'Save Notes' : <span className="flex items-center gap-1.5"><Edit2 size={12} /> Edit</span>}
            </Button>
          </div>

          {!isEditingNotes ? (
            <p className="text-xs text-light-text dark:text-dark-text bg-slate-50 dark:bg-slate-900/30 border border-slate-200/50 dark:border-slate-700/50 p-3 rounded-xl leading-relaxed whitespace-pre-wrap">
              {patient.notes || 'No clinical notes added yet.'}
            </p>
          ) : (
            <textarea
              rows={4}
              value={noteText}
              onChange={e => setNoteText(e.target.value)}
              className="w-full p-3 border border-light-border dark:border-dark-border rounded-xl bg-white dark:bg-dark-card text-xs text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary"
              placeholder="Enter patient observations, prescriptions, and updates..."
            />
          )}
        </div>

        {/* Emergency Contact */}
        <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-5 shadow-sm space-y-2 text-xs">
          <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Next of Kin / Contact</span>
          <div className="flex justify-between font-bold text-light-text dark:text-dark-text">
            <span>{patient.emergencyContact.name} ({patient.emergencyContact.relation})</span>
            <span className="text-primary hover:underline cursor-pointer select-none">{patient.emergencyContact.phone}</span>
          </div>
        </div>

        {/* Activity Timeline */}
        <div className="bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-5 shadow-sm space-y-4">
          <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider block">Triage Timeline</span>
          
          <div className="relative border-l border-slate-200 dark:border-slate-800 ml-2 space-y-4 pl-4 text-xs">
            {patient.timeline.map((event) => (
              <div key={event.id} className="relative">
                <span className="absolute -left-6.5 top-0.5 h-3.5 w-3.5 rounded-full border-2 border-white dark:border-slate-900 bg-primary flex items-center justify-center">
                  <span className="h-1.5 w-1.5 rounded-full bg-white"></span>
                </span>
                <span className="text-[10px] text-light-muted dark:text-dark-muted">
                  {new Date(event.time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </span>
                <p className="font-semibold text-light-text dark:text-dark-text mt-0.5">
                  {event.event}
                </p>
              </div>
            ))}
          </div>
        </div>

      </div>
    </Drawer>
  );
};
