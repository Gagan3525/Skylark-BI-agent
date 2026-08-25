import { ChatResponse, SummaryMetrics } from '../types';

const BASE_URL = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '');
const API_BASE = BASE_URL ? `${BASE_URL}/api` : '/api';
const HEALTH_URL = BASE_URL ? `${BASE_URL}/health` : '/health';

async function safeJsonFetch<T>(url: string, options?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(url, options);
  } catch (err: any) {
    throw new Error(`Network connection error. Could not reach server at ${url}.`);
  }

  const text = await response.text();

  if (!text || !text.trim()) {
    throw new Error(`Server returned empty response (HTTP ${response.status}).`);
  }

  let data: any;
  try {
    data = JSON.parse(text);
  } catch (e) {
    if (text.includes('<!DOCTYPE') || text.includes('<html')) {
      throw new Error(`Received HTML error page instead of API JSON (HTTP ${response.status}). Check backend URL configuration.`);
    }
    throw new Error(`Invalid JSON output from server (HTTP ${response.status}).`);
  }

  if (!response.ok) {
    const detailMsg = data && (data.detail || data.message || data.error);
    throw new Error(detailMsg ? `API Error (${response.status}): ${detailMsg}` : `API Error (HTTP ${response.status})`);
  }

  return data as T;
}

export async function sendChatMessage(message: string): Promise<ChatResponse> {
  return safeJsonFetch<ChatResponse>(`${API_BASE}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ message }),
  });
}

export async function fetchSummaryMetrics(): Promise<SummaryMetrics> {
  return safeJsonFetch<SummaryMetrics>(`${API_BASE}/metrics/summary`);
}

export async function checkHealth(): Promise<{ status: string; monday_connected: boolean; gemini_configured: boolean; openai_configured: boolean; deals_count: number; work_orders_count: number }> {
  return safeJsonFetch<{ status: string; monday_connected: boolean; gemini_configured: boolean; openai_configured: boolean; deals_count: number; work_orders_count: number }>(HEALTH_URL);
}
