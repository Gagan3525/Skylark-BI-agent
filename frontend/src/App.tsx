import { useState, useEffect } from 'react';
import { Header } from './components/Header';
import { MetricCards } from './components/MetricCards';
import { ChatInterface } from './components/ChatInterface';
import { Message, SummaryMetrics } from './types';
import { sendChatMessage, fetchSummaryMetrics, checkHealth } from './services/api';

export function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [summaryMetrics, setSummaryMetrics] = useState<SummaryMetrics | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const loadInitialData = async () => {
    setIsLoading(true);
    setErrorMsg(null);
    try {
      await checkHealth();
      const metrics = await fetchSummaryMetrics();
      setSummaryMetrics(metrics);
    } catch (err: any) {
      console.error('Failed to load initial data:', err);
      const details = err.message ? `: ${err.message}` : '. Please ensure the server is running.';
      setErrorMsg(`I couldn't refresh the latest business data${details}`);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadInitialData();
  }, []);

  const handleSendMessage = async (text: string) => {
    const userMsg: Message = {
      id: Date.now().toString(),
      sender: 'user',
      content: text,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    setIsLoading(true);
    setErrorMsg(null);

    try {
      const response = await sendChatMessage(text);

      const assistantMsg: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        content: response.answer,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        sources: response.sources,
        assumptions: response.assumptions,
        dataQuality: response.data_quality,
        metrics: response.metrics,
        clarificationNeeded: response.clarification_needed,
      };

      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err: any) {
      console.error('Chat error:', err);
      const errAssistantMsg: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        content: `I couldn't process your request right now. ${err.message || 'Please try again.'}`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, errAssistantMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col font-sans">
      <Header
        onRefresh={loadInitialData}
        isLoading={isLoading}
      />

      <main className="flex-1 max-w-6xl w-full mx-auto p-6 flex flex-col">
        {errorMsg && (
          <div className="mb-6 p-4 bg-amber-50 border border-amber-200 rounded-2xl text-amber-900 text-sm flex items-center justify-between shadow-sm">
            <span>{errorMsg}</span>
            <button
              onClick={loadInitialData}
              className="px-4 py-1.5 bg-slate-900 hover:bg-slate-800 text-white rounded-xl text-xs font-semibold shadow-sm transition-colors"
            >
              Retry
            </button>
          </div>
        )}

        <MetricCards
          metrics={summaryMetrics}
          onSelectQuery={handleSendMessage}
        />

        <ChatInterface
          messages={messages}
          onSendMessage={handleSendMessage}
          isLoading={isLoading}
        />
      </main>

      <footer className="py-6 px-6 text-center text-xs text-slate-400 border-t border-slate-200/60">
        Skylark BI · Executive intelligence
      </footer>
    </div>
  );
}
