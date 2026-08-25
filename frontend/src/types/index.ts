export interface DataQualityMetrics {
  total_records: number;
  missing_value_count: number;
  usable_value_count: number;
  usable_percentage: number;
  missing_critical_dates_count: number;
  invalid_dates_count: number;
  duplicate_identifiers_count: number;
  notes: string[];
}

export interface DataQualityReport {
  deals_quality: DataQualityMetrics;
  work_orders_quality: DataQualityMetrics;
  overall_caveats: string[];
}

export interface ChatResponse {
  answer: string;
  metrics: Record<string, any>;
  data_quality?: DataQualityReport;
  sources: string[];
  assumptions: string[];
  clarification_needed?: string | null;
}

export interface Message {
  id: string;
  sender: 'user' | 'assistant';
  content: string;
  timestamp: string;
  sources?: string[];
  assumptions?: string[];
  dataQuality?: DataQualityReport;
  metrics?: Record<string, any>;
  clarificationNeeded?: string | null;
}

export interface SummaryMetrics {
  pipeline: {
    total_pipeline_value: number;
    weighted_pipeline_value: number;
    open_deals_count: number;
    total_deals_count: number;
  };
  operations: {
    total_receivables: number;
    total_work_orders_count: number;
    at_risk_count: number;
  };
  data_quality: DataQualityReport;
}
