import React, { useState, useMemo } from 'react';
import { Search, Filter, ShieldAlert, Heart, Calendar, ArrowRight, X, FileSearch, Siren, CalendarClock, PlusCircle } from 'lucide-react';
import { useQueue } from '../../context/QueueContext';
import { apiFetch } from '../../lib/api';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../ui/Card';
import { Input } from '../ui/Input';

interface WorkspaceSearchProps {
  onViewPatient: (patientId: string) => void;
}

interface ReportSearchResult {
  patientId: string;
  hospitalId: string;
  hospitalName: string;
  report: {
    patientName: string;
    age?: number;
    diagnosis: string;
    medicalTests: Record<string, string>;
    treatmentDone: string[];
  };
  analysis: Record<string, any>;
  ranking: {
    severityScore: number;
    riskLevel: string;
    emergencyAlert: boolean;
    departmentRouting: string;
    queuePosition: number;
    queueSize: number;
    wouldRankAbove: number;
    estimatedWaitMinutes: number;
    recommendedSlot: string;
    triageSummary: string;
  };
}

const ANALYSIS_LABELS: [string, string][] = [
  ['treatmentHistory', 'Treatment History'],
  ['treatmentSuccessRate', 'Treatment Success Rate'],
  ['diseaseVsNormal', 'How This Differs From Normal'],
  ['patientImpact', 'Patient Impact'],
  ['sideEffects', 'Side Effects'],
  ['resistanceOrPriorFailures', 'Resistance / Prior Treatment Failures'],
  ['comorbiditiesAndPolypharmacy', 'Comorbidities & Polypharmacy'],
];

export const WorkspaceSearch: React.FC<WorkspaceSearchProps> = ({ onViewPatient }) => {
  const { patients, doctors, hospitals, refreshWorkspace } = useQueue();

  // Hospital Records Lookup state
  const [lookupHospital, setLookupHospital] = useState('');
  const [lookupPatientId, setLookupPatientId] = useState('');
  const [lookupLoading, setLookupLoading] = useState(false);
  const [lookupError, setLookupError] = useState('');
  const [reportResult, setReportResult] = useState<ReportSearchResult | null>(null);
  const [admitting, setAdmitting] = useState(false);

  const runReportLookup = async () => {
    if (!lookupHospital || !lookupPatientId.trim()) {
      setLookupError('Select a hospital and enter a patient ID (e.g. PAT001).');
      return;
    }
    setLookupLoading(true);
    setLookupError('');
    setReportResult(null);
    try {
      const data = await apiFetch<ReportSearchResult>(
        `/api/doctor-portal/search-report?hospitalId=${encodeURIComponent(lookupHospital)}&patientId=${encodeURIComponent(lookupPatientId.trim().toUpperCase())}`
      );
      setReportResult(data);
    } catch (err: any) {
      setLookupError(err.message || 'Report lookup failed');
    } finally {
      setLookupLoading(false);
    }
  };

  const admitFromReport = async () => {
    if (!reportResult) return;
    setAdmitting(true);
    try {
      await apiFetch('/api/doctor-portal/queue/admit-from-report', {
        method: 'POST',
        body: {
          patientName: reportResult.report.patientName,
          diagnosis: reportResult.report.diagnosis,
          age: reportResult.report.age || 0,
          severityScore: reportResult.ranking.severityScore,
          sourcePatientId: reportResult.patientId,
        },
      });
      await refreshWorkspace();
      setReportResult(null);
      setLookupPatientId('');
    } catch (err: any) {
      setLookupError(err.message || 'Failed to admit patient');
    } finally {
      setAdmitting(false);
    }
  };

  const rankBadge = (level: string) =>
    level === 'Critical' ? 'critical' : level === 'High' ? 'high' : level === 'Medium' ? 'medium' : 'low';

  // Search States
  const [query, setQuery] = useState('');
  const [selectedSeverity, setSelectedSeverity] = useState<string>('All');
  const [selectedStatus, setSelectedStatus] = useState<string>('All');
  const [selectedDoctor, setSelectedDoctor] = useState<string>('All');

  // Filter Reset
  const handleClearFilters = () => {
    setQuery('');
    setSelectedSeverity('All');
    setSelectedStatus('All');
    setSelectedDoctor('All');
  };

  // Filter Patients List
  const filteredPatients = useMemo(() => {
    return patients.filter(pat => {
      // 1. Text Search query (ID, Name, Disease)
      const matchesText = 
        pat.id.toLowerCase().includes(query.toLowerCase()) ||
        pat.name.toLowerCase().includes(query.toLowerCase()) ||
        pat.disease.toLowerCase().includes(query.toLowerCase()) ||
        pat.symptoms.some(s => s.toLowerCase().includes(query.toLowerCase()));

      // 2. Severity filter
      const matchesSeverity = selectedSeverity === 'All' || pat.riskLevel === selectedSeverity;

      // 3. Status filter
      const matchesStatus = selectedStatus === 'All' || pat.status === selectedStatus;

      // 4. Doctor filter
      const matchesDoctor = selectedDoctor === 'All' || pat.assignedDoctor === selectedDoctor;

      return matchesText && matchesSeverity && matchesStatus && matchesDoctor;
    });
  }, [patients, query, selectedSeverity, selectedStatus, selectedDoctor]);

  const getSeverityBadgeColor = (level: string) => {
    switch (level) {
      case 'Critical': return 'critical';
      case 'High': return 'high';
      case 'Medium': return 'medium';
      default: return 'low';
    }
  };

  const getStatusBadgeColor = (status: string) => {
    switch (status) {
      case 'Completed': return 'success';
      case 'In Treatment': return 'info';
      default: return 'gray';
    }
  };

  return (
    <div className="space-y-6">
      
      {/* Title */}
      <div>
        <h1 className="text-2xl font-black tracking-tight text-light-text dark:text-dark-text">Search Patients Database</h1>
        <p className="text-xs text-light-muted dark:text-dark-muted mt-1">
          Perform high-speed index queries and filter through current active queues and historical admissions.
        </p>
      </div>

      {/* Hospital Records Lookup (HOSPID + Patient ID -> AI report summary + emergency ranking) */}
      <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
        <div className="flex items-center gap-2 mb-3">
          <FileSearch size={18} className="text-primary" />
          <h3 className="text-sm font-black tracking-tight text-light-text dark:text-dark-text">Hospital Records Lookup</h3>
        </div>
        <p className="text-xs text-light-muted dark:text-dark-muted mb-4">
          Fetch a patient's hospital report by Hospital ID + Patient ID. The AI summarizes the report and ranks the
          patient's emergency intensity against your live queue for scheduling.
        </p>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <select
            value={lookupHospital}
            onChange={e => setLookupHospital(e.target.value)}
            className="py-2 px-3 border border-light-border dark:border-dark-border rounded-xl bg-white dark:bg-dark-card text-xs text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary h-[42px]"
          >
            <option value="">Select Hospital ID...</option>
            {hospitals.map(h => (
              <option key={h.hospitalId} value={h.hospitalId}>{h.hospitalId} — {h.hospitalName}</option>
            ))}
          </select>
          <Input
            placeholder="Patient ID (e.g. PAT001)"
            value={lookupPatientId}
            onChange={e => setLookupPatientId(e.target.value)}
            leftIcon={<Search size={16} />}
          />
          <Button onClick={runReportLookup} disabled={lookupLoading} className="h-[42px]">
            {lookupLoading ? 'Analyzing report with AI…' : 'Search Report'}
          </Button>
        </div>
        {lookupError && (
          <div className="mt-3 p-3 rounded-xl bg-critical/10 border border-critical/20 text-xs text-critical flex items-center gap-2">
            <ShieldAlert size={16} className="shrink-0" />
            <span>{lookupError}</span>
          </div>
        )}

        {reportResult && (
          <div className="mt-5 space-y-4 border-t border-light-border dark:border-dark-border/40 pt-4">

            {/* Patient + report header */}
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-[10px] font-bold text-slate-400 uppercase">{reportResult.patientId} · {reportResult.hospitalName}</span>
                  <Badge variant={rankBadge(reportResult.ranking.riskLevel)}>{reportResult.ranking.riskLevel}</Badge>
                </div>
                <h4 className="text-base font-black text-light-text dark:text-dark-text">
                  {reportResult.report.patientName}{reportResult.report.age ? `, ${reportResult.report.age}` : ''} — {reportResult.report.diagnosis}
                </h4>
              </div>
              <Button onClick={admitFromReport} disabled={admitting} size="sm" className="flex items-center gap-1.5">
                <PlusCircle size={14} />
                <span>{admitting ? 'Admitting…' : 'Admit to Queue'}</span>
              </Button>
            </div>

            {/* Emergency Ranking / Scheduling box */}
            <div className="rounded-2xl border border-primary/20 bg-primary/5 dark:bg-primary/10 p-4">
              <div className="flex items-center gap-2 mb-3">
                <Siren size={16} className="text-critical" />
                <span className="text-xs font-black uppercase tracking-wider text-light-text dark:text-dark-text">Emergency Intensity Ranking & Scheduling</span>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-center">
                <div className="rounded-xl bg-white dark:bg-dark-card border border-light-border dark:border-dark-border p-3">
                  <div className="text-2xl font-black text-critical">{reportResult.ranking.severityScore}</div>
                  <div className="text-[9px] font-bold text-light-muted uppercase tracking-wider mt-1">AI Severity Score</div>
                </div>
                <div className="rounded-xl bg-white dark:bg-dark-card border border-light-border dark:border-dark-border p-3">
                  <div className="text-2xl font-black text-light-text dark:text-dark-text">#{reportResult.ranking.queuePosition}</div>
                  <div className="text-[9px] font-bold text-light-muted uppercase tracking-wider mt-1">Queue Position (of {reportResult.ranking.queueSize + 1})</div>
                </div>
                <div className="rounded-xl bg-white dark:bg-dark-card border border-light-border dark:border-dark-border p-3">
                  <div className="text-2xl font-black text-light-text dark:text-dark-text">{reportResult.ranking.wouldRankAbove}</div>
                  <div className="text-[9px] font-bold text-light-muted uppercase tracking-wider mt-1">Patients Outranked</div>
                </div>
                <div className="rounded-xl bg-white dark:bg-dark-card border border-light-border dark:border-dark-border p-3">
                  <div className="text-sm font-black text-primary flex items-center justify-center gap-1 h-8"><CalendarClock size={14} />{reportResult.ranking.recommendedSlot}</div>
                  <div className="text-[9px] font-bold text-light-muted uppercase tracking-wider mt-1">Recommended Slot</div>
                </div>
              </div>
              {reportResult.ranking.triageSummary && (
                <p className="text-xs text-light-muted dark:text-dark-muted mt-3">
                  <b>Triage:</b> {reportResult.ranking.triageSummary}
                  {reportResult.ranking.departmentRouting && <> · <b>Route to:</b> {reportResult.ranking.departmentRouting}</>}
                </p>
              )}
            </div>

            {/* AI Deep Analysis fields */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {ANALYSIS_LABELS.map(([key, label]) => {
                const value = reportResult.analysis?.[key];
                if (!value || (Array.isArray(value) && value.length === 0)) return null;
                return (
                  <div key={key} className="rounded-xl border border-light-border dark:border-dark-border p-3">
                    <div className="text-[9px] font-bold text-light-muted uppercase tracking-wider">{label}</div>
                    <p className="text-xs text-light-text dark:text-dark-text mt-1 leading-relaxed">
                      {Array.isArray(value) ? value.join(', ') : String(value)}
                    </p>
                  </div>
                );
              })}
            </div>
            {reportResult.analysis?.disclaimer && (
              <p className="text-[10px] text-light-muted dark:text-dark-muted italic">{reportResult.analysis.disclaimer}</p>
            )}
          </div>
        )}
      </Card>

      {/* Search and Filters Bar */}
      <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
        <div className="flex flex-col gap-4">
          
          {/* Main search bar */}
          <div className="flex flex-col sm:flex-row gap-3">
            <div className="flex-1">
              <Input
                placeholder="Search by Patient ID, Name, Disease, or Symptoms..."
                value={query}
                onChange={e => setQuery(e.target.value)}
                leftIcon={<Search size={18} />}
                rightIcon={
                  query && (
                    <button 
                      onClick={() => setQuery('')}
                      className="p-1 rounded hover:bg-slate-100 dark:hover:bg-slate-800 text-light-muted"
                    >
                      <X size={14} />
                    </button>
                  )
                }
              />
            </div>
            {(query || selectedSeverity !== 'All' || selectedStatus !== 'All' || selectedDoctor !== 'All') && (
                <Button variant="outline" onClick={handleClearFilters} className="shrink-0 h-[42px] px-4 font-bold text-xs text-critical border-critical/20 hover:bg-critical/10 dark:hover:bg-critical/20">
                Reset Filters
              </Button>
            )}
          </div>

          {/* Secondary filter dropdowns */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 border-t border-light-border dark:border-dark-border/40 pt-4">
            
            {/* Severity Filter */}
            <div className="flex flex-col gap-1.5">
              <label className="text-[10px] font-bold text-light-muted uppercase tracking-wider">Filter by Severity</label>
              <select
                value={selectedSeverity}
                onChange={e => setSelectedSeverity(e.target.value)}
                className="py-2 px-3 border border-light-border dark:border-dark-border rounded-xl bg-white dark:bg-dark-card text-xs text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary h-[40px]"
              >
                <option value="All">All Severity Levels</option>
                <option value="Critical">Critical</option>
                <option value="High">High</option>
                <option value="Medium">Medium</option>
                <option value="Low">Low</option>
              </select>
            </div>

            {/* Status Filter */}
            <div className="flex flex-col gap-1.5">
              <label className="text-[10px] font-bold text-light-muted uppercase tracking-wider">Filter by Status</label>
              <select
                value={selectedStatus}
                onChange={e => setSelectedStatus(e.target.value)}
                className="py-2 px-3 border border-light-border dark:border-dark-border rounded-xl bg-white dark:bg-dark-card text-xs text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary h-[40px]"
              >
                <option value="All">All Statuses</option>
                <option value="Waiting">Waiting</option>
                <option value="In Treatment">In Treatment</option>
                <option value="Completed">Completed</option>
              </select>
            </div>

            {/* Doctor Filter */}
            <div className="flex flex-col gap-1.5">
              <label className="text-[10px] font-bold text-light-muted uppercase tracking-wider">Filter by Practitioner</label>
              <select
                value={selectedDoctor}
                onChange={e => setSelectedDoctor(e.target.value)}
                className="py-2 px-3 border border-light-border dark:border-dark-border rounded-xl bg-white dark:bg-dark-card text-xs text-light-text dark:text-dark-text focus:outline-none focus:ring-2 focus:ring-primary h-[40px]"
              >
                <option value="All">All Staff Members</option>
                {doctors.map(d => (
                  <option key={d.id} value={d.name}>
                    {d.name}
                  </option>
                ))}
              </select>
            </div>

          </div>

        </div>
      </Card>

      {/* Search results list */}
      <div className="space-y-4">
        <div className="flex justify-between items-center text-xs">
          <span className="font-bold text-light-muted">Showing {filteredPatients.length} patient results</span>
        </div>

        {filteredPatients.length === 0 ? (
          <Card className="p-12 text-center border border-light-border dark:border-dark-border">
            <Search size={36} className="mx-auto text-slate-300 dark:text-slate-700 mb-3" />
            <h3 className="text-sm font-bold text-light-text dark:text-dark-text">No patients match query</h3>
            <p className="text-xs text-light-muted dark:text-dark-muted mt-1 max-w-sm mx-auto">
              Verify the spelling of the patient name, patient ID number, or try resetting the active filters.
            </p>
          </Card>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredPatients.map((pat) => (
              <Card
                key={pat.id}
                hoverEffect
                className="flex flex-col justify-between border border-light-border dark:border-dark-border group"
                onClick={() => onViewPatient(pat.id)}
              >
                <div className="space-y-4">
                  {/* Photo and ID/Name Header */}
                  <div className="flex items-center gap-3">
                    <img
                      src={pat.photoUrl}
                      alt={pat.name}
                      className="h-11 w-11 rounded-xl object-cover border border-slate-200 dark:border-slate-800"
                    />
                    <div className="min-w-0">
                      <div className="flex items-center gap-1.5">
                        <span className="text-[10px] font-bold text-slate-400 uppercase">{pat.id}</span>
                        <Badge variant={getSeverityBadgeColor(pat.riskLevel)}>
                          {pat.riskLevel}
                        </Badge>
                      </div>
                      <h4 className="text-sm font-bold text-light-text dark:text-dark-text truncate group-hover:text-primary transition-colors">
                        {pat.name}
                      </h4>
                    </div>
                  </div>

                  {/* Complaint Details */}
                  <div className="space-y-2 border-t border-light-border dark:border-dark-border/40 pt-3">
                    <div>
                      <span className="text-[9px] text-light-muted uppercase font-bold block">Admitting Diagnosis</span>
                      <p className="text-xs font-bold text-light-text dark:text-dark-text truncate mt-0.5">{pat.disease}</p>
                    </div>
                    <div className="flex justify-between items-center text-xs">
                      <div>
                        <span className="text-[9px] text-light-muted uppercase font-bold block">Vitals (BP / HR)</span>
                        <span className="font-semibold text-light-text dark:text-dark-text mt-0.5 block">{pat.vitals.bp} | {pat.vitals.heartRate} bpm</span>
                      </div>
                      <div className="text-right">
                        <span className="text-[9px] text-light-muted uppercase font-bold block">SpO2 Level</span>
                        <span className={`font-bold mt-0.5 block ${pat.vitals.o2 < 93 ? 'text-critical' : 'text-success'}`}>{pat.vitals.o2}%</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Footer details */}
                <div className="border-t border-light-border dark:border-dark-border/40 pt-3.5 mt-4 flex items-center justify-between">
                  <div className="flex items-center gap-1 text-[10px] text-light-muted font-bold uppercase">
                    <Calendar size={12} />
                    <span>Admitted {new Date(pat.arrivalTime).toLocaleDateString()}</span>
                  </div>
                  <Button 
                    variant="ghost" 
                    size="sm" 
                    onClick={(e) => {
                      e.stopPropagation();
                      onViewPatient(pat.id);
                    }}
                    className="h-7 px-2 font-bold text-primary flex items-center gap-1 group-hover:bg-primary group-hover:text-white transition-all rounded-lg"
                  >
                    <span>View Chart</span>
                    <ArrowRight size={12} />
                  </Button>
                </div>

              </Card>
            ))}
          </div>
        )}
      </div>

    </div>
  );
};
