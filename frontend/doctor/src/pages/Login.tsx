import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Activity, Mail, Lock, Eye, EyeOff, ShieldAlert, Building2, BadgeCheck, User, Stethoscope } from 'lucide-react';
import { useQueue } from '../context/QueueContext';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';

export const Login: React.FC = () => {
  const { login, register, currentUser, hospitals } = useQueue();
  const navigate = useNavigate();

  const [mode, setMode] = useState<'login' | 'register'>('login');

  // Login fields
  const [hospitalId, setHospitalId] = useState('');
  const [doctorId, setDoctorId] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  // Register fields
  const [regName, setRegName] = useState('');
  const [regEmail, setRegEmail] = useState('');
  const [regSpecialty, setRegSpecialty] = useState('');
  const [regHospitalId, setRegHospitalId] = useState('');
  const [regPassword, setRegPassword] = useState('');
  const [assignedId, setAssignedId] = useState<{ doctorId: string; hospitalName: string } | null>(null);

  const [errors, setErrors] = useState<{ general?: string }>({});
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (currentUser) navigate('/dashboard');
  }, [currentUser, navigate]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrors({});
    if (!hospitalId) return setErrors({ general: 'Select your hospital (HOSPID001 - HOSPID003).' });
    if (!doctorId.trim()) return setErrors({ general: 'Doctor ID is required (e.g. DOCID001).' });
    if (!password) return setErrors({ general: 'Password is required.' });

    setIsLoading(true);
    const err = await login(hospitalId, doctorId.trim().toUpperCase(), password);
    setIsLoading(false);
    if (err) setErrors({ general: err });
    else navigate('/dashboard');
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrors({});
    if (!regName.trim() || !regEmail.trim() || !regPassword || !regHospitalId) {
      return setErrors({ general: 'Name, email, password and hospital are all required.' });
    }
    if (regPassword.length < 8) {
      return setErrors({ general: 'Password must be at least 8 characters.' });
    }
    setIsLoading(true);
    try {
      const res = await register({
        name: regName.trim(),
        email: regEmail.trim(),
        password: regPassword,
        specialty: regSpecialty.trim() || 'General Medicine',
        hospitalId: regHospitalId,
      });
      setAssignedId({ doctorId: res.doctorId, hospitalName: res.hospitalName });
      // Pre-fill login form with the new credentials
      setHospitalId(regHospitalId);
      setDoctorId(res.doctorId);
      setPassword('');
      setMode('login');
    } catch (err: any) {
      setErrors({ general: err.message || 'Registration failed' });
    } finally {
      setIsLoading(false);
    }
  };

  const hospitalSelect = (value: string, onChange: (v: string) => void) => (
    <div className="flex flex-col gap-1.5">
      <label className="text-xs font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider flex items-center gap-1.5">
        <Building2 size={13} /> Hospital
      </label>
      <select
        value={value}
        onChange={e => onChange(e.target.value)}
        className="py-2.5 px-3 border border-slate-200 dark:border-slate-700 rounded-xl bg-white dark:bg-dark-card text-sm text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary"
      >
        <option value="">Select your hospital...</option>
        {hospitals.map(h => (
          <option key={h.hospitalId} value={h.hospitalId}>
            {h.hospitalId} — {h.hospitalName}
          </option>
        ))}
      </select>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-dark-bg text-light-text dark:text-dark-text transition-colors duration-300">

      {/* Login Form (full-width, centered) */}
      <div className="w-full flex flex-col justify-between p-8 md:p-12 lg:p-16">

        {/* Top Header Logo */}
        <div className="flex items-center gap-2.5">
          <div className="h-10 w-10 bg-primary flex items-center justify-center rounded-2xl shadow-glow-primary">
            <Activity className="text-white h-5.5 w-5.5" />
          </div>
          <div>
            <span className="font-bold text-xl tracking-tight text-light-text dark:text-dark-text">MEDORA</span>
            <span className="text-primary font-bold text-xl"> Doctor</span>
          </div>
        </div>

        {/* Core Container */}
        <div className="max-w-md w-full mx-auto my-auto py-10">
          <motion.div
            key={mode}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <h1 className="text-3xl font-extrabold tracking-tight mb-2">
              {mode === 'login' ? 'Clinical Workspace Sign In' : 'Practitioner Registration'}
            </h1>
            <p className="text-sm text-light-muted dark:text-dark-muted mb-8">
              {mode === 'login'
                ? 'Sign in with your Hospital ID and Doctor ID to access the patient triage queue.'
                : 'Register under your hospital. Your Doctor ID (DOCID...) is assigned automatically.'}
            </p>

            {assignedId && mode === 'login' && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className="mb-6 p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-sm text-emerald-500 flex items-center gap-3"
              >
                <BadgeCheck size={20} className="shrink-0" />
                <span>
                  Registration successful at <b>{assignedId.hospitalName}</b>.
                  Your Doctor ID is <b>{assignedId.doctorId}</b> — use it to log in below.
                </span>
              </motion.div>
            )}

            {errors.general && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className="mb-6 p-4 rounded-xl bg-critical/10 dark:bg-critical/20 border border-critical/20 dark:border-critical/40 text-sm text-critical flex items-center gap-3"
              >
                <ShieldAlert size={20} className="shrink-0" />
                <span>{errors.general}</span>
              </motion.div>
            )}

            {mode === 'login' ? (
              <form onSubmit={handleLogin} className="space-y-5">
                {hospitalSelect(hospitalId, setHospitalId)}

                <Input
                  label="Doctor ID"
                  placeholder="DOCID001"
                  type="text"
                  value={doctorId}
                  onChange={(e) => setDoctorId(e.target.value)}
                  leftIcon={<BadgeCheck size={18} />}
                />

                <Input
                  label="Security Password"
                  placeholder="••••••••"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  leftIcon={<Lock size={18} />}
                  rightIcon={
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="p-1 rounded-md hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
                    >
                      {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                    </button>
                  }
                />

                <Button type="submit" fullWidth size="lg" disabled={isLoading} className="mt-6">
                  {isLoading ? (
                    <div className="flex items-center gap-2">
                      <span className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
                      <span>Securing Connection...</span>
                    </div>
                  ) : (
                    <span>Secure Login</span>
                  )}
                </Button>

                <p className="text-sm text-center text-light-muted dark:text-dark-muted pt-2">
                  New practitioner?{' '}
                  <button type="button" onClick={() => { setMode('register'); setErrors({}); }} className="text-primary font-semibold hover:underline">
                    Register with your hospital
                  </button>
                </p>
              </form>
            ) : (
              <form onSubmit={handleRegister} className="space-y-4">
                <Input
                  label="Full Name"
                  placeholder="Dr. Priya Raman"
                  type="text"
                  value={regName}
                  onChange={(e) => setRegName(e.target.value)}
                  leftIcon={<User size={18} />}
                />
                <Input
                  label="Email"
                  placeholder="doctor@hospital.org"
                  type="email"
                  value={regEmail}
                  onChange={(e) => setRegEmail(e.target.value)}
                  leftIcon={<Mail size={18} />}
                />
                <Input
                  label="Specialty"
                  placeholder="Cardiology (optional)"
                  type="text"
                  value={regSpecialty}
                  onChange={(e) => setRegSpecialty(e.target.value)}
                  leftIcon={<Stethoscope size={18} />}
                />
                {hospitalSelect(regHospitalId, setRegHospitalId)}
                <Input
                  label="Password (min 8 characters)"
                  placeholder="••••••••"
                  type="password"
                  value={regPassword}
                  onChange={(e) => setRegPassword(e.target.value)}
                  leftIcon={<Lock size={18} />}
                />

                <Button type="submit" fullWidth size="lg" disabled={isLoading} className="mt-4">
                  {isLoading ? (
                    <div className="flex items-center gap-2">
                      <span className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
                      <span>Registering...</span>
                    </div>
                  ) : (
                    <span>Register & Get Doctor ID</span>
                  )}
                </Button>

                <p className="text-sm text-center text-light-muted dark:text-dark-muted pt-2">
                  Already registered?{' '}
                  <button type="button" onClick={() => { setMode('login'); setErrors({}); }} className="text-primary font-semibold hover:underline">
                    Back to sign in
                  </button>
                </p>
              </form>
            )}
          </motion.div>
        </div>

        {/* Footer */}
        <div className="flex flex-col sm:flex-row sm:justify-between items-center text-xs text-light-muted dark:text-dark-muted gap-2">
          <span>© {new Date().getFullYear()} MEDORA AI Health Platform</span>
          <div className="flex gap-4">
            <a href="#terms" className="hover:underline">Terms of Service</a>
            <a href="#privacy" className="hover:underline">Privacy Policy</a>
          </div>
        </div>

      </div>

    </div>
  );
};
