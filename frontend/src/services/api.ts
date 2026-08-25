import { ChatResponse, SummaryMetrics } from '../types';

const API_BASE = '/api';

export async function sendChatMessage(message: string): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ message }),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`API Error (${response.status}): ${errorText}`);
  }

  return response.json();
}

export async function fetchSummaryMetrics(): Promise<SummaryMetrics> {
  const response = await fetch(`${API_BASE}/metrics/summary`);
  if (!response.ok) {
    throw new Error(`Failed to fetch summary metrics`);
  }
  return response.json();
}

export async function checkHealth(): Promise<{ status: string; monday_connected: boolean; openai_configured: boolean; deals_count: number; work_orders_count: number }> {
  const response = await fetch('/health');
  if (!response.ok) {
    throw new Error('Health check failed');
  }
  return response.json();
}
