import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Plus, Siren, Flame, PhoneCall, UserPlus, BellRing } from 'lucide-react';
import { useQueue } from '../context/QueueContext';
import { Modal } from './ui/Modal';
import { Button } from './ui/Button';
import { Input } from './ui/Input';

export const FloatingFAB: React.FC = () => {
  const { addEmergencyAdmission, triggerCodeBlue } = useQueue();
  const [isOpen, setIsOpen] = useState(false);

  // Modal States
  const [showAdmissionModal, setShowAdmissionModal] = useState(false);
  const [showCodeBlueModal, setShowCodeBlueModal] = useState(false);

  // Form States - Admission
  const [name, setName] = useState('');
  const [age, setAge] = useState('');
  const [gender, setGender] = useState<'Male' | 'Female' | 'Other'>('Male');
  const [disease, setDisease] = useState('');
  const [symptoms, setSymptoms] = useState('');
  const [severityScore, setSeverityScore] = useState(50);
  const [bp, setBp] = useState('120/80');
  const [hr, setHr] = useState(80);
  const [temp, setTemp] = useState(98.6);
  const [o2, setO2] = useState(98);
  const [notes, setNotes] = useState('');
  const [contactName, setContactName] = useState('');
  const [contactPhone, setContactPhone] = useState('');

  // Form States - Code Blue
  const [room, setRoom] = useState('');

  const handleAdmissionSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!name || !age || !disease) {
      alert('Please fill out Name, Age, and Primary Diagnosis.');
      return;
    }

    addEmergencyAdmission({
      name,
      age: parseInt(age, 10),
      gender,
      disease,
      symptoms: symptoms.split(',').map(s => s.trim()).filter(Boolean),
      severityScore: Number(severityScore),
      assignedDoctor: null,
      status: 'Waiting',
      vitals: {
        bp,
        heartRate: Number(hr),
        temp: Number(temp),
        o2: Number(o2)
      },
      medicalHistory: ['Admitted via Quick Emergency Intake'],
      notes,
      emergencyContact: {
        name: contactName || 'Spouse / Next of Kin',
        relation: 'Emergency Contact',
        phone: contactPhone || '+1 (555) 000-1122'
      },
      photoUrl: 'https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=150&h=150&fit=crop&crop=face'
    });

    // Reset Form
    setName('');
    setAge('');
    setDisease('');
    setSymptoms('');
    setSeverityScore(50);
    setBp('120/80');
    setHr(80);
    setTemp(98.6);
    setO2(98);
    setNotes('');
    setContactName('');
    setContactPhone('');
    
    setShowAdmissionModal(false);
  };

  const handleCodeBlueSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!room) {
      alert('Please specify a room number or bay.');
      return;
    }
    triggerCodeBlue(room);
    setRoom('');
    setShowCodeBlueModal(false);
  };

  // Speed Dial options
  const actions = [
    {
      icon: <UserPlus size={18} />,
      label: 'Emergency Admission',
      color: 'bg-primary text-white hover:bg-primary-hover',
      onClick: () => {
        setShowAdmissionModal(true);
        setIsOpen(false);
      }
    },
    {
      icon: <Siren size={18} />,
      label: 'Code Blue Alert',
      color: 'bg-critical text-white hover:bg-critical-hover shadow-glow-critical animate-pulse',
      onClick: () => {
        setShowCodeBlueModal(true);
        setIsOpen(false);
      }
    },
    {
      icon: <PhoneCall size={18} />,
      label: 'Page Triage Staff',
      color: 'bg-warning text-white hover:bg-warning-hover',
      onClick: () => {
        alert('All triage nurses and standby residents have been paged.');
        setIsOpen(false);
      }
    }
  ];

  return (
    <>
      <div className="fixed bottom-6 right-6 z-40 flex flex-col items-end gap-3.5">
        
        {/* Expanded Dial Panel */}
        <AnimatePresence>
          {isOpen && (
            <motion.div
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 15 }}
              className="flex flex-col items-end gap-3"
            >
              {actions.map((act, index) => (
                <div key={index} className="flex items-center gap-3">
                  <motion.span
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="text-xs font-bold bg-light-card dark:bg-dark-card border border-light-border dark:border-dark-border px-3 py-1.5 rounded-xl shadow-premium text-light-text dark:text-dark-text"
                  >
                    {act.label}
                  </motion.span>
                  <motion.button
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.9 }}
                    onClick={act.onClick}
                    className={`h-11 w-11 rounded-full flex items-center justify-center shadow-lg transition-transform ${act.color}`}
                  >
                    {act.icon}
                  </motion.button>
                </div>
              ))}
            </motion.div>
          )}
        </AnimatePresence>

        {/* Main Floating Button */}
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => setIsOpen(!isOpen)}
          className={`h-14 w-14 rounded-full flex items-center justify-center text-white shadow-2xl z-50 focus:outline-none transition-colors ${
            isOpen ? 'bg-slate-700 hover:bg-slate-800' : 'bg-critical hover:bg-critical-hover shadow-glow-critical'
          }`}
        >
          <motion.div
            animate={{ rotate: isOpen ? 45 : 0 }}
            transition={{ duration: 0.2 }}
          >
            <Plus size={24} />
          </motion.div>
        </motion.button>

      </div>

      {/* Emergency Admission Modal */}
      <Modal
        isOpen={showAdmissionModal}
        onClose={() => setShowAdmissionModal(false)}
        title="Quick Emergency Patient Admission"
        size="lg"
      >
        <form onSubmit={handleAdmissionSubmit} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="Patient Full Name *"
              placeholder="e.g. John Miller"
              value={name}
              onChange={e => setName(e.target.value)}
              required
            />
            <div className="flex gap-4">
              <div className="w-1/3">
                <Input
                  label="Age *"
                  placeholder="e.g. 45"
                  type="number"
                  value={age}
                  onChange={e => setAge(e.target.value)}
                  required
                />
              </div>
              <div className="w-2/3 flex flex-col gap-1.5">
                <label className="text-xs font-semibold text-light-muted dark:text-dark-muted uppercase tracking-wider">
                  Gender *
                </label>
                <select
                  value={gender}
                  onChange={e => setGender(e.target.value as any)}
                  className="w-full py-2.5 px-3 border border-light-border dark:border-dark-border rounded-xl bg-white dark:bg-dark-card/50 text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary text-sm h-[42px]"
                >
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Other">Other</option>
                </select>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="Primary Complaint / Diagnosis *"
              placeholder="e.g. Acute Appendicitis"
              value={disease}
              onChange={e => setDisease(e.target.value)}
              required
            />
            <Input
              label="Symptoms (comma-separated)"
              placeholder="e.g. abdominal pain, fever, nausea"
              value={symptoms}
              onChange={e => setSymptoms(e.target.value)}
            />
          </div>

          {/* Vitals */}
          <div className="border border-light-border dark:border-dark-border rounded-2xl p-4 bg-slate-50/50 dark:bg-slate-900/20">
            <h4 className="text-xs font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider mb-3">Triage Vitals</h4>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <Input
                label="Blood Pressure"
                placeholder="120/80"
                value={bp}
                onChange={e => setBp(e.target.value)}
              />
              <Input
                label="Heart Rate (BPM)"
                type="number"
                value={hr}
                onChange={e => setHr(Number(e.target.value))}
              />
              <Input
                label="Temp (°F)"
                type="number"
                step="0.1"
                value={temp}
                onChange={e => setTemp(Number(e.target.value))}
              />
              <Input
                label="SpO2 (%)"
                type="number"
                value={o2}
                onChange={e => setO2(Number(e.target.value))}
              />
            </div>
          </div>

          {/* Severity Score slider */}
          <div className="flex flex-col gap-2">
            <div className="flex justify-between items-center text-sm font-semibold">
              <label className="text-xs font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider">Severity Triaging (0 - 100)</label>
              <span className={`px-2 py-0.5 rounded text-xs text-white font-bold ${
                severityScore >= 80 ? 'bg-critical' : severityScore >= 60 ? 'bg-warning' : severityScore >= 30 ? 'bg-warning/80' : 'bg-success'
              }`}>
                Score: {severityScore}
              </span>
            </div>
            <input
              type="range"
              min="0"
              max="100"
              value={severityScore}
              onChange={e => setSeverityScore(Number(e.target.value))}
              className="w-full h-1.5 bg-slate-200 dark:bg-slate-700 rounded-lg appearance-none cursor-pointer accent-primary"
            />
            <div className="flex justify-between text-[10px] text-light-muted dark:text-dark-muted">
              <span>Low (0-29)</span>
              <span>Medium (30-59)</span>
              <span>High (60-79)</span>
              <span>Critical (80-100)</span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="Emergency Contact Name"
              placeholder="Next of kin name"
              value={contactName}
              onChange={e => setContactName(e.target.value)}
            />
            <Input
              label="Emergency Contact Phone"
              placeholder="+1 (555) 123-4567"
              value={contactPhone}
              onChange={e => setContactPhone(e.target.value)}
            />
          </div>

          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-semibold text-light-muted dark:text-dark-muted uppercase tracking-wider">Admitting Notes</label>
            <textarea
              rows={2}
              placeholder="Initial practitioner clinical observations..."
              value={notes}
              onChange={e => setNotes(e.target.value)}
              className="w-full py-2 px-3 border border-light-border dark:border-dark-border rounded-xl bg-white dark:bg-dark-card/50 text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary text-sm"
            />
          </div>

          <div className="flex justify-end gap-3 pt-2">
            <Button variant="outline" type="button" onClick={() => setShowAdmissionModal(false)}>
              Cancel
            </Button>
            <Button variant="primary" type="submit">
              Admit Patient to Queue
            </Button>
          </div>
        </form>
      </Modal>

      {/* Code Blue Modal */}
      <Modal
        isOpen={showCodeBlueModal}
        onClose={() => setShowCodeBlueModal(false)}
        title="⚠️ Trigger Emergency Code Blue"
        size="sm"
      >
        <form onSubmit={handleCodeBlueSubmit} className="space-y-4">
          <p className="text-sm text-light-muted dark:text-dark-muted">
            This will raise a hospital-wide critical code blue alarm for cardiac arrest or other immediate life-threatening events.
          </p>
          <Input
            label="Location / Room Number *"
            placeholder="e.g. ICU Room 302, ER Bay A"
            value={room}
            onChange={e => setRoom(e.target.value)}
            required
            autoFocus
          />
          <div className="flex justify-end gap-3 pt-2">
            <Button variant="outline" type="button" onClick={() => setShowCodeBlueModal(false)}>
              Cancel
            </Button>
            <Button variant="critical" type="submit">
              Trigger Code Blue
            </Button>
          </div>
        </form>
      </Modal>
    </>
  );
};
