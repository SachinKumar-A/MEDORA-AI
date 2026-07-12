import React from 'react';
import { 
  AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell, 
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend 
} from 'recharts';
import { Activity, TrendingUp, Clock, BarChart2, ShieldAlert, Award } from 'lucide-react';
import { useQueue } from '../../context/QueueContext';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../ui/Card';

export const WorkspaceAnalytics: React.FC = () => {
  const { patients } = useQueue();

  const activePatients = patients.filter(p => p.status !== 'Completed');
  const critical = activePatients.filter(p => p.riskLevel === 'Critical').length;
  const high = activePatients.filter(p => p.riskLevel === 'High').length;
  const medium = activePatients.filter(p => p.riskLevel === 'Medium').length;
  const low = activePatients.filter(p => p.riskLevel === 'Low').length;

  // 1. Severity Distribution Data
  const severityData = [
    { name: 'Critical', value: critical, color: '#EF4444' },
    { name: 'High', value: high, color: '#EF4444' },
    { name: 'Medium', value: medium, color: '#F5A623' },
    { name: 'Low', value: low, color: '#34C759' },
  ].filter(d => d.value > 0);

  // 2. Weekly Patient Volumes (Dynamic Mock)
  const weeklyData = [
    { day: 'Mon', Admissions: 35, Emergency: 8 },
    { day: 'Tue', Admissions: 42, Emergency: 12 },
    { day: 'Wed', Admissions: 31, Emergency: 6 },
    { day: 'Thu', Admissions: 50, Emergency: 15 },
    { day: 'Fri', Admissions: 48, Emergency: 10 },
    { day: 'Sat', Admissions: 62, Emergency: 18 },
    { day: 'Sun', Admissions: 55, Emergency: 14 }
  ];

  // 3. Waiting Times compared (Dynamic Mock)
  const waitingTimeData = [
    { severity: 'Critical', Target: 0, Actual: 2 },
    { severity: 'High', Target: 15, Actual: 18 },
    { severity: 'Medium', Target: 45, Actual: 41 },
    { severity: 'Low', Target: 90, Actual: 72 },
  ];

  // 4. Department Workload Data
  const departmentWorkloadData = [
    { name: 'ER Desk', Patients: activePatients.filter(p => p.disease.includes('Asthma') || p.disease.includes('Tonsillitis') || p.disease.includes('Migraine')).length + 1 },
    { name: 'Trauma Unit', Patients: activePatients.filter(p => p.disease.includes('Fractured') || p.disease.includes('Appendicitis')).length },
    { name: 'Cardiology', Patients: activePatients.filter(p => p.disease.includes('Myocardial')).length },
    { name: 'Endocrinology', Patients: activePatients.filter(p => p.disease.includes('Ketoacidosis')).length },
    { name: 'Stroke / Neuro', Patients: activePatients.filter(p => p.disease.includes('Concussion')).length },
  ];

  return (
    <div className="space-y-6">
      
      {/* Title */}
      <div>
        <h1 className="text-2xl font-black tracking-tight text-light-text dark:text-dark-text">Queue Load Analytics</h1>
        <p className="text-xs text-light-muted dark:text-dark-muted mt-1">
          Perform clinical data analysis on admission metrics, wait-time performance, and staffing stress indices.
        </p>
      </div>

      {/* Grid 1: Main Admissions & Distributions */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Weekly Trend Chart */}
        <Card className="lg:col-span-2 border border-light-border dark:border-dark-border" hoverEffect={false}>
          <CardHeader>
            <div className="flex justify-between items-center">
              <div>
                <CardTitle>Weekly Admissions Trend</CardTitle>
                <CardDescription>Comparison of general admissions and high-risk emergencies over the last 7 days</CardDescription>
              </div>
              <div className="flex items-center gap-1 bg-emerald-500/10 text-emerald-500 text-xs px-2.5 py-1 rounded-full font-bold border border-emerald-500/20">
                <TrendingUp size={12} />
                <span>+12.4% Load</span>
              </div>
            </div>
          </CardHeader>
          <CardContent className="mt-4">
            <div className="h-[250px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={weeklyData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorAdmissions" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#4F9CF9" stopOpacity={0.2}/>
                      <stop offset="95%" stopColor="#4F9CF9" stopOpacity={0.0}/>
                    </linearGradient>
                    <linearGradient id="colorEmergency" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#EF4444" stopOpacity={0.2}/>
                      <stop offset="95%" stopColor="#EF4444" stopOpacity={0.0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#DCECF6" className="dark:stroke-slate-800/40" />
                  <XAxis dataKey="day" tick={{ fontSize: 10, fill: '#64748B' }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 10, fill: '#64748B' }} axisLine={false} tickLine={false} />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'rgba(255, 255, 255, 0.9)', 
                      borderRadius: '12px',
                      border: '1px solid #DCECF6',
                      fontSize: '11px',
                      boxShadow: '0 4px 12px rgba(15, 23, 42, 0.05)'
                    }} 
                  />
                  <Legend verticalAlign="top" height={36} iconSize={8} iconType="circle" wrapperStyle={{ fontSize: '11px', fontWeight: 'bold' }} />
                  <Area type="monotone" dataKey="Admissions" stroke="#4F9CF9" strokeWidth={2} fillOpacity={1} fill="url(#colorAdmissions)" />
                  <Area type="monotone" dataKey="Emergency" stroke="#EF4444" strokeWidth={2} fillOpacity={1} fill="url(#colorEmergency)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        {/* Severity Distribution Donut */}
        <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
          <CardHeader>
            <CardTitle>Active Load Severity</CardTitle>
            <CardDescription>Relative division of active triage patients</CardDescription>
          </CardHeader>
          <CardContent className="mt-4 flex flex-col items-center">
            {severityData.length === 0 ? (
              <div className="h-[200px] flex items-center justify-center text-xs text-light-muted">
                No active patients.
              </div>
            ) : (
              <div className="h-[180px] w-full relative">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={severityData}
                      cx="50%"
                      cy="50%"
                      innerRadius={55}
                      outerRadius={75}
                      paddingAngle={3}
                      dataKey="value"
                    >
                      {severityData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
                {/* Custom center content */}
                <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
                  <span className="text-xl font-black text-light-text dark:text-dark-text">{activePatients.length}</span>
                  <span className="text-[9px] font-bold text-light-muted uppercase tracking-wider">Active Loads</span>
                </div>
              </div>
            )}
            
            {/* Color key */}
            <div className="grid grid-cols-2 gap-x-6 gap-y-2 mt-4 text-[10px] font-bold text-light-muted">
              {severityData.map((d, i) => (
                <div key={i} className="flex items-center gap-1.5">
                  <span className="h-2 w-2 rounded-full" style={{ backgroundColor: d.color }}></span>
                  <span>{d.name}: {d.value}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

      </div>

      {/* Grid 2: Wait Times & Workload */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* Waiting Time targets vs actuals */}
        <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
          <CardHeader>
            <CardTitle>Wait Time Performance (Min)</CardTitle>
            <CardDescription>Target wait limits vs actual patient waiting averages</CardDescription>
          </CardHeader>
          <CardContent className="mt-4">
            <div className="h-[250px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={waitingTimeData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#DCECF6" className="dark:stroke-slate-800/40" />
                  <XAxis dataKey="severity" tick={{ fontSize: 10, fill: '#64748B' }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 10, fill: '#64748B' }} axisLine={false} tickLine={false} />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'rgba(255, 255, 255, 0.9)', 
                      borderRadius: '12px',
                      fontSize: '11px',
                      boxShadow: '0 4px 12px rgba(15, 23, 42, 0.05)'
                    }} 
                  />
                  <Legend verticalAlign="top" height={36} iconSize={8} iconType="circle" wrapperStyle={{ fontSize: '11px', fontWeight: 'bold' }} />
                  <Bar dataKey="Target" fill="#EEF7FD" radius={[4, 4, 0, 0]} barSize={20} />
                  <Bar dataKey="Actual" fill="#4F9CF9" radius={[4, 4, 0, 0]} barSize={20} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        {/* Department Workload Breakdown */}
        <Card className="border border-light-border dark:border-dark-border" hoverEffect={false}>
          <CardHeader>
            <CardTitle>Department Workload Index</CardTitle>
            <CardDescription>Active patient occupancy breakdown across hospital wings</CardDescription>
          </CardHeader>
          <CardContent className="mt-4">
            <div className="h-[250px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={departmentWorkloadData} layout="vertical" margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#DCECF6" className="dark:stroke-slate-800/40" />
                  <XAxis type="number" tick={{ fontSize: 10, fill: '#64748B' }} axisLine={false} tickLine={false} />
                  <YAxis dataKey="name" type="category" tick={{ fontSize: 10, fill: '#64748B' }} axisLine={false} tickLine={false} width={80} />
                  <Tooltip />
                  <Bar dataKey="Patients" fill="#4F9CF9" radius={[0, 4, 4, 0]} barSize={16} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

      </div>

    </div>
  );
};
