import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { UserCheck, Trash2, Edit2, Clipboard, ArrowUpRight, Award, Stethoscope } from 'lucide-react';
import { useQueue } from '../../context/QueueContext';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../ui/Card';

interface WorkspaceQueueProps {
  onViewPatient: (patientId: string) => void;
}

export const WorkspaceQueue: React.FC<WorkspaceQueueProps> = ({ onViewPatient }) => {
  const { patients, doctors, updateSeverity, assignDoctor, updatePatientStatus, triggerCodeBlue } = useQueue();

  const [editingSeverityId, setEditingSeverityId] = useState<string | null>(null);
  const [tempSeverity, setTempSeverity] = useState<number>(50);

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

  const handleSeverityEditClick = (id: string, currentScore: number) => {
    setEditingSeverityId(id);
    setTempSeverity(currentScore);
  };

  const handleSeveritySave = (id: string) => {
    updateSeverity(id, tempSeverity);
    setEditingSeverityId(null);
  };

  return (
    <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
      <CardHeader className="pb-4">
        <div>
          <CardTitle>Clinical Patient Priority Queue</CardTitle>
          <CardDescription>Live list automatically ordered by priority levels (Critical, High, Medium, Low) and arrival timestamp.</CardDescription>
        </div>
      </CardHeader>

      <CardContent>
        <div className="overflow-x-auto select-none">
          <table className="w-full text-left border-collapse min-w-[1200px]">
            <thead>
              <tr className="border-b border-light-border dark:border-dark-border text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider">
                <th className="pb-3 pl-4">Rank</th>
                <th className="pb-3">Patient ID</th>
                <th className="pb-3">Name</th>
                <th className="pb-3">Age/Sex</th>
                <th className="pb-3">Complaint / Disease</th>
                <th className="pb-3">Symptoms</th>
                <th className="pb-3">Severity Score</th>
                <th className="pb-3">Risk Level</th>
                <th className="pb-3">Arrival</th>
                <th className="pb-3">Wait Time</th>
                <th className="pb-3">Assigned Doctor</th>
                <th className="pb-3">Status</th>
                <th className="pb-3 text-right pr-4">Actions</th>
              </tr>
            </thead>
            
            <motion.tbody 
              layout 
              className="divide-y divide-light-border/40 dark:divide-dark-border/40 text-xs"
            >
              {patients.map((pat, index) => {
                const isActive = pat.status !== 'Completed';
                const isCriticalRow = isActive && pat.riskLevel === 'Critical';
                return (
                  <motion.tr
                    key={pat.id}
                    layoutId={`row-${pat.id}`}
                    transition={{ type: 'spring', stiffness: 350, damping: 32 }}
                    className={`group transition-colors ${
                      isCriticalRow
                        ? 'bg-critical/10 dark:bg-critical/20 border-l-4 border-l-critical shadow-glow-critical animate-pulse-slow'
                        : !isActive
                          ? 'opacity-60 bg-slate-50/30 dark:bg-slate-900/10'
                          : ''
                    }`}
                  >
                    
                    {/* Rank */}
                    <td className="py-3.5 pl-4 font-black text-slate-400">
                      {isActive ? `#${index + 1}` : '—'}
                    </td>

                    {/* ID */}
                    <td className="py-3.5 font-bold text-light-text dark:text-dark-text">
                      {pat.id}
                    </td>

                    {/* Name */}
                    <td className="py-3.5 font-bold text-light-text dark:text-dark-text">
                      <div className="flex items-center gap-2">
                        <img
                          src={pat.photoUrl}
                          alt={pat.name}
                          className="h-7 w-7 rounded-full object-cover border border-slate-200 dark:border-slate-800 shrink-0"
                        />
                        <span className="truncate max-w-[120px]">{pat.name}</span>
                      </div>
                    </td>

                    {/* Age / Sex */}
                    <td className="py-3.5 font-semibold text-light-text dark:text-dark-text">
                      {pat.age}y / {pat.gender.charAt(0)}
                    </td>

                    {/* Disease */}
                    <td className="py-3.5 font-semibold text-light-text dark:text-dark-text">
                      <span className="truncate max-w-[140px] block">{pat.disease}</span>
                    </td>

                    {/* Symptoms */}
                    <td className="py-3.5">
                      <div className="flex flex-wrap gap-1 max-w-[180px]">
                        {pat.symptoms.slice(0, 2).map((sym, i) => (
                          <span key={i} className="text-[10px] px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-light-muted dark:text-dark-muted font-medium border border-slate-200/30 dark:border-slate-700/30">
                            {sym}
                          </span>
                        ))}
                        {pat.symptoms.length > 2 && (
                          <span className="text-[10px] text-light-muted px-1 py-0.5">
                            +{pat.symptoms.length - 2}
                          </span>
                        )}
                      </div>
                    </td>

                    {/* Severity Score */}
                    <td className="py-3.5">
                      {editingSeverityId === pat.id ? (
                        <div className="flex items-center gap-2" onClick={e => e.stopPropagation()}>
                          <input
                            type="range"
                            min="0"
                            max="100"
                            value={tempSeverity}
                            onChange={e => setTempSeverity(Number(e.target.value))}
                            className="w-16 accent-primary"
                          />
                          <span className="font-bold w-6">{tempSeverity}</span>
                          <button
                            onClick={() => handleSeveritySave(pat.id)}
                            className="p-1 rounded bg-primary text-white hover:bg-primary-hover font-bold text-[10px]"
                          >
                            Save
                          </button>
                        </div>
                      ) : (
                        <div 
                          className="flex items-center gap-2 cursor-pointer hover:bg-slate-100 dark:hover:bg-slate-800 px-1.5 py-0.5 rounded-lg w-fit transition-colors"
                          onClick={() => handleSeverityEditClick(pat.id, pat.severityScore)}
                          title="Click to edit severity score inline"
                        >
                          <div className="w-10 bg-slate-100 dark:bg-slate-800 h-1.5 rounded-full overflow-hidden shrink-0">
                            <div 
                              className={`h-full rounded-full ${
                                pat.severityScore >= 80 ? 'bg-critical' : pat.severityScore >= 60 ? 'bg-warning' : pat.severityScore >= 30 ? 'bg-warning/80' : 'bg-success'
                              }`}
                              style={{ width: `${pat.severityScore}%` }}
                            ></div>
                          </div>
                          <span className="font-black text-light-text dark:text-dark-text">{pat.severityScore}</span>
                          <Edit2 size={10} className="text-light-muted opacity-0 group-hover:opacity-100 transition-opacity" />
                        </div>
                      )}
                    </td>

                    {/* Risk Level badge */}
                    <td className="py-3.5">
                      <Badge 
                        variant={getSeverityBadgeColor(pat.riskLevel)} 
                        pulse={pat.riskLevel === 'Critical' && isActive}
                      >
                        {pat.riskLevel}
                      </Badge>
                    </td>

                    {/* Arrival */}
                    <td className="py-3.5 text-light-muted dark:text-dark-muted font-medium">
                      {new Date(pat.arrivalTime).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </td>

                    {/* Wait Time */}
                    <td className="py-3.5 text-light-muted dark:text-dark-muted font-medium">
                      {pat.status === 'Completed'
                        ? 'Discharged'
                        : pat.estimatedWaitingTime === 0
                          ? 'Immediate'
                          : `${pat.estimatedWaitingTime} mins`}
                    </td>

                    {/* Doctor Assignment dropdown */}
                    <td className="py-3.5">
                      <div onClick={e => e.stopPropagation()}>
                        <select
                          value={pat.assignedDoctor || ''}
                          onChange={e => assignDoctor(pat.id, e.target.value || null)}
                          className="py-1 px-2 border border-light-border dark:border-dark-border rounded-lg bg-transparent text-xs text-light-text dark:text-dark-text focus:outline-none focus:ring-1 focus:ring-primary w-[140px]"
                        >
                          <option value="">Standby (Unassigned)</option>
                          {doctors.map(d => (
                            <option key={d.id} value={d.name}>
                              {d.name}
                            </option>
                          ))}
                        </select>
                      </div>
                    </td>

                    {/* Status */}
                    <td className="py-3.5">
                      <Badge variant={getStatusBadgeColor(pat.status)}>
                        {pat.status}
                      </Badge>
                    </td>

                    {/* Actions buttons */}
                    <td className="py-3.5 text-right pr-4" onClick={e => e.stopPropagation()}>
                      <div className="flex flex-col items-end gap-2">
                        <div className="flex flex-wrap justify-end gap-1.5">
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => onViewPatient(pat.id)}
                            className="h-7 px-2 font-bold hover:bg-slate-100 dark:hover:bg-slate-800"
                          >
                            View Details
                          </Button>
                          {isCriticalRow && (
                            <>
                              <Button
                                variant="outline"
                                size="sm"
                                onClick={() => {
                                  if (pat.assignedDoctor) {
                                    window.alert(`Calling ${pat.assignedDoctor} for ${pat.name}`);
                                  } else {
                                    window.alert(`No doctor assigned yet for ${pat.name}`);
                                  }
                                }}
                                className="h-7 px-2 text-[10px] font-bold"
                              >
                                Call Doctor
                              </Button>
                              <Button
                                variant="critical"
                                size="sm"
                                onClick={() => triggerCodeBlue(pat.id)}
                                className="h-7 px-2 text-[10px] font-bold"
                              >
                                Emergency Response
                              </Button>
                              <Button
                                variant="success"
                                size="sm"
                                onClick={() => updatePatientStatus(pat.id, 'Completed')}
                                className="h-7 px-2 text-[10px] font-bold"
                              >
                                Mark Attended
                              </Button>
                            </>
                          )}
                          {!isCriticalRow && (
                            isActive ? (
                              <Button
                                variant="success"
                                size="sm"
                                onClick={() => updatePatientStatus(pat.id, 'Completed')}
                                className="h-7 px-2 text-[10px] font-bold"
                              >
                                Discharge
                              </Button>
                            ) : (
                              <Button
                                variant="outline"
                                size="sm"
                                onClick={() => updatePatientStatus(pat.id, 'Waiting')}
                                className="h-7 px-2 text-[10px] font-bold"
                              >
                                Re-admit
                              </Button>
                            )
                          )}
                        </div>
                        {isCriticalRow && (
                          <span className="text-[10px] font-bold text-critical uppercase tracking-[0.18em]">
                            CRITICAL
                          </span>
                        )}
                      </div>
                    </td>

                  </motion.tr>
                );
              })}
            </motion.tbody>

          </table>
        </div>
      </CardContent>
    </Card>
  );
};
