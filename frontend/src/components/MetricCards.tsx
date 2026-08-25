import React from 'react';
import { TrendingUp, DollarSign, FileText, AlertTriangle } from 'lucide-react';
import { SummaryMetrics } from '../types';

interface MetricCardsProps {
  metrics: SummaryMetrics | null;
  onSelectQuery?: (query: string) => void;
}

export const MetricCards: React.FC<MetricCardsProps> = ({ metrics, onSelectQuery }) => {
  if (!metrics) return null;

  const formatCurrency = (amount: number) => {
    if (amount >= 10000000) {
      return `₹${(amount / 10000000).toFixed(2)} Cr`;
    } else if (amount >= 100000) {
      return `₹${(amount / 100000).toFixed(2)} L`;
    }
    return `₹${amount.toLocaleString('en-IN')}`;
  };

  const cards = [
    {
      title: 'Open Pipeline',
      value: formatCurrency(metrics.pipeline.total_pipeline_value),
      subtitle: `${metrics.pipeline.open_deals_count} open deals`,
      icon: DollarSign,
      color: 'bg-white border-slate-200 text-slate-900',
      query: 'What is our open pipeline value?'
    },
    {
      title: 'Weighted Pipeline',
      value: formatCurrency(metrics.pipeline.weighted_pipeline_value),
      subtitle: 'Probability adjusted',
      icon: TrendingUp,
      color: 'bg-white border-slate-200 text-slate-900',
      query: 'Which sectors have the strongest pipeline?'
    },
    {
      title: 'Outstanding Receivables',
      value: formatCurrency(metrics.operations.total_receivables),
      subtitle: 'Active work orders',
      icon: FileText,
      color: 'bg-white border-slate-200 text-slate-900',
      query: 'What are our biggest receivables?'
    },
    {
      title: 'Operational Risks',
      value: metrics.operations.at_risk_count.toString(),
      subtitle: 'Overdue or delayed WOs',
      icon: AlertTriangle,
      color: 'bg-white border-slate-200 text-slate-900',
      query: 'Where are our biggest work-order risks?'
    }
  ];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8 animate-fade-in">
      {cards.map((card, idx) => {
        const Icon = card.icon;
        return (
          <div
            key={idx}
            onClick={() => onSelectQuery && onSelectQuery(card.query)}
            className="p-5 rounded-2xl bg-white border border-slate-200/90 shadow-sm hover:shadow-md hover:border-slate-300 transition-all duration-200 cursor-pointer group"
          >
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">{card.title}</span>
              <div className="w-8 h-8 rounded-lg bg-slate-100 group-hover:bg-slate-900 group-hover:text-white text-slate-600 flex items-center justify-center transition-colors">
                <Icon className="w-4 h-4" />
              </div>
            </div>
            <div className="text-2xl font-extrabold text-slate-900 tracking-tight mb-1">{card.value}</div>
            <div className="text-xs text-slate-500 font-medium">{card.subtitle}</div>
          </div>
        );
      })}
    </div>
  );
};
