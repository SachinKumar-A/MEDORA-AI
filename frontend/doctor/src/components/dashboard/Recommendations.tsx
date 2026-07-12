import React from 'react';
import { Sparkles, ArrowRight, ShieldAlert, Clock, UserCheck } from 'lucide-react';
import { useQueue } from '../../context/QueueContext';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../ui/Card';

interface RecommendationsProps {
  onViewPatient: (patientId: string) => void;
}

export const Recommendations: React.FC<RecommendationsProps> = ({ onViewPatient }) => {
  const { recommendations } = useQueue();

  const getIcon = (type: string) => {
    switch (type) {
      case 'immediate_treatment':
        return <ShieldAlert className="text-critical h-4 w-4" />;
      case 'waiting_time_exceeded':
        return <Clock className="text-warning h-4 w-4" />;
      default:
        return <UserCheck className="text-primary h-4 w-4" />;
    }
  };

  const getBorder = (urgency: string) => {
    if (urgency === 'high') return 'border-l-4 border-l-critical';
    if (urgency === 'medium') return 'border-l-4 border-l-warning';
    return 'border-l-4 border-l-blue-500';
  };

  return (
    <Card className="h-full border border-light-border dark:border-dark-border" hoverEffect={false}>
      <CardHeader className="flex flex-row items-center gap-2 pb-0">
        <div className="p-1.5 rounded-lg bg-primary/10 text-primary">
          <Sparkles size={16} className="animate-pulse" />
        </div>
        <div>
          <CardTitle>AI Smart Advisor</CardTitle>
          <CardDescription>Real-time queue efficiency recommendations</CardDescription>
        </div>
      </CardHeader>
      
      <CardContent className="mt-4 space-y-3">
        {recommendations.slice(0, 4).map((rec) => (
          <div
            key={rec.id}
            onClick={() => onViewPatient(rec.patientId)}
            className={`p-3.5 rounded-xl border border-light-border dark:border-dark-border bg-slate-50/40 dark:bg-slate-900/20 hover:bg-white dark:hover:bg-dark-card transition-all cursor-pointer group flex items-start gap-3 ${getBorder(rec.urgency)}`}
          >
            <div className="p-1.5 rounded-lg bg-white dark:bg-dark-card border border-slate-200/50 dark:border-slate-800 shadow-sm shrink-0 mt-0.5">
              {getIcon(rec.type)}
            </div>
            
            <div className="flex-1 min-w-0">
              <p className="text-xs text-light-text dark:text-dark-text font-bold leading-snug group-hover:text-primary transition-colors">
                {rec.message}
              </p>
              <div className="flex justify-between items-center mt-2.5">
                <span className="text-[9px] text-light-muted dark:text-dark-muted font-semibold uppercase">
                  Patient: {rec.patientId}
                </span>
                <span className="text-[10px] text-primary font-bold flex items-center gap-1 group-hover:translate-x-0.5 transition-transform">
                  <span>Open Chart</span>
                  <ArrowRight size={10} />
                </span>
              </div>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
};
