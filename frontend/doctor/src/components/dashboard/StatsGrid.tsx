import React from 'react';
import { motion } from 'framer-motion';
import { Users, ShieldAlert, AlertTriangle, Activity, CheckCircle, Clock } from 'lucide-react';
import { useQueue } from '../../context/QueueContext';
import { Card } from '../ui/Card';

export const StatsGrid: React.FC = () => {
  const { patients } = useQueue();

  const total = patients.length;
  const critical = patients.filter(p => p.riskLevel === 'Critical' && p.status !== 'Completed').length;
  const high = patients.filter(p => p.riskLevel === 'High' && p.status !== 'Completed').length;
  const medium = patients.filter(p => p.riskLevel === 'Medium' && p.status !== 'Completed').length;
  const low = patients.filter(p => p.riskLevel === 'Low' && p.status !== 'Completed').length;
  const waiting = patients.filter(p => p.status === 'Waiting').length;
  const completed = patients.filter(p => p.status === 'Completed').length;

  const stats = [
    {
      title: 'Total Patients',
      value: total,
      icon: <Users size={18} className="text-primary" />,
      bg: 'bg-primary/5 dark:bg-primary/10 border-primary/20',
      description: 'Active admissions log',
    },
    {
      title: 'Critical Level',
      value: critical,
      icon: <ShieldAlert size={18} className="text-critical animate-pulse" />,
      bg: 'bg-critical/10 dark:bg-critical/20 border-critical/20 shadow-[0_0_15px_rgba(229,57,53,0.06)]',
      description: 'Immediate response',
      pulse: critical > 0
    },
    {
      title: 'High Priority',
      value: high,
      icon: <AlertTriangle size={18} className="text-warning" />,
      bg: 'bg-warning/10 dark:bg-warning/20 border-warning/20',
      description: 'Triage within 15 mins',
    },
    {
      title: 'Medium & Low',
      value: medium + low,
      icon: <Activity size={18} className="text-emerald-500" />,
      bg: 'bg-emerald-500/5 dark:bg-emerald-500/10 border-emerald-500/20',
      description: 'Stable vitals monitoring',
    },
    {
      title: 'Waiting Queue',
      value: waiting,
      icon: <Clock size={18} className="text-indigo-500" />,
      bg: 'bg-indigo-500/5 dark:bg-indigo-500/10 border-indigo-500/20',
      description: 'Awaiting bed assignment',
    },
    {
      title: 'Completed Today',
      value: completed,
      icon: <CheckCircle size={18} className="text-success" />,
      bg: 'bg-green-500/5 dark:bg-green-500/10 border-green-500/20',
      description: 'Discharged practitioners',
    },
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
      {stats.map((stat, idx) => (
        <Card
          key={idx}
          className={`p-4 border ${stat.bg} ${stat.pulse ? 'ring-1 ring-critical/30' : ''}`}
          hoverEffect
        >
          <div className="flex justify-between items-center mb-2.5">
            <span className="text-[10px] font-bold text-light-muted dark:text-dark-muted uppercase tracking-wider">
              {stat.title}
            </span>
            <div className="p-1.5 rounded-lg bg-white dark:bg-dark-card border border-slate-200/50 dark:border-slate-800 shadow-sm shrink-0">
              {stat.icon}
            </div>
          </div>
          <div className="flex items-baseline gap-1.5">
            <span className="text-2xl font-black text-light-text dark:text-dark-text tracking-tight">
              {stat.value}
            </span>
          </div>
          <span className="text-[9px] text-light-muted dark:text-dark-muted block mt-1.5 leading-none">
            {stat.description}
          </span>
        </Card>
      ))}
    </div>
  );
};
