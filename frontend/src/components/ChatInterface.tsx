import React, { useState, useRef, useEffect } from 'react';
import { ArrowUp, Sparkles, AlertCircle, Info, ChevronDown, ChevronUp, CheckCircle2 } from 'lucide-react';
import { Message } from '../types';

interface ChatInterfaceProps {
  messages: Message[];
  onSendMessage: (text: string) => void;
  isLoading: boolean;
}

export const SUGGESTED_CARDS = [
  {
    category: 'Pipeline',
    title: 'How is our Energy pipeline looking?',
    query: 'How is our Energy pipeline looking this quarter?'
  },
  {
    category: 'Revenue',
    title: 'What is our total open pipeline?',
    query: 'What is our open pipeline value?'
  },
  {
    category: 'Sectors',
    title: 'Which sectors are strongest?',
    query: 'Which sectors have the strongest sales pipeline?'
  },
  {
    category: 'Operations',
    title: 'Where are our biggest work-order risks?',
    query: 'Where are our biggest work-order risks?'
  },
  {
    category: 'Leadership',
    title: 'Prepare a leadership update',
    query: 'Prepare a leadership update for this quarter.'
  }
];

export const ChatInterface: React.FC<ChatInterfaceProps> = ({
  messages,
  onSendMessage,
  isLoading,
}) => {
  const [input, setInput] = useState('');
  const [expandedDetails, setExpandedDetails] = useState<Record<string, boolean>>({});
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    onSendMessage(input.trim());
    setInput('');
  };

  const toggleDetails = (msgId: string) => {
    setExpandedDetails((prev) => ({ ...prev, [msgId]: !prev[msgId] }));
  };

  const renderFormattedContent = (content: string) => {
    const lines = content.split('\n');
    return (
      <div className="space-y-3 text-slate-800 text-sm leading-relaxed">
        {lines.map((line, idx) => {
          if (line.startsWith('### ')) {
            return (
              <h3 key={idx} className="text-base font-bold text-slate-900 mt-5 mb-2 border-b border-slate-100 pb-1">
                {line.replace('### ', '')}
              </h3>
            );
          } else if (line.startsWith('## ')) {
            return (
              <h2 key={idx} className="text-lg font-extrabold text-slate-900 mt-6 mb-2">
                {line.replace('## ', '')}
              </h2>
            );
          } else if (line.startsWith('- ') || line.startsWith('* ')) {
            const text = line.substring(2);
            return (
              <div key={idx} className="flex items-start gap-2.5 ml-1">
                <span className="w-1.5 h-1.5 rounded-full bg-slate-900 mt-2 shrink-0"></span>
                <span dangerouslySetInnerHTML={{ __html: formatBold(text) }} />
              </div>
            );
          } else if (line.startsWith('> ')) {
            return (
              <div key={idx} className="p-3 bg-amber-50 border border-amber-200 rounded-xl text-amber-900 my-3 text-xs flex items-start gap-2">
                <AlertCircle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                <span dangerouslySetInnerHTML={{ __html: formatBold(line.replace('> ', '')) }} />
              </div>
            );
          } else if (line.trim() === '') {
            return <div key={idx} className="h-1" />;
          } else {
            return (
              <p key={idx} dangerouslySetInnerHTML={{ __html: formatBold(line) }} />
            );
          }
        })}
      </div>
    );
  };

  const formatBold = (text: string) => {
    return text.replace(/\*\*(.*?)\*\*/g, '<strong class="font-semibold text-slate-950">$1</strong>');
  };

  return (
    <div className="flex flex-col w-full max-w-4xl mx-auto">
      {/* Empty State / Hero section */}
      {messages.length === 0 ? (
        <div className="py-12 px-4 flex flex-col items-center text-center animate-fade-in">
          <div className="w-12 h-12 rounded-2xl bg-slate-900 text-white flex items-center justify-center mb-6 shadow-md">
            <Sparkles className="w-6 h-6" />
          </div>
          <h2 className="text-3xl font-extrabold text-slate-900 tracking-tight mb-2">
            Good morning. What would you like to know?
          </h2>
          <p className="text-slate-500 text-base max-w-md mb-8">
            Ask about pipeline, revenue, operations, sectors, or risks.
          </p>

          {/* Centered Large Executive Input */}
          <form onSubmit={handleSubmit} className="w-full max-w-2xl relative mb-10">
            <div className="relative flex items-center">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask a business question..."
                disabled={isLoading}
                className="w-full bg-white border border-slate-300 focus:border-slate-900 text-slate-900 placeholder-slate-400 text-base rounded-2xl px-6 py-4 pr-14 shadow-lg focus:outline-none focus:ring-2 focus:ring-slate-900/10 transition-all"
              />
              <button
                type="submit"
                disabled={!input.trim() || isLoading}
                className="absolute right-3 p-2.5 bg-slate-900 hover:bg-slate-800 text-white rounded-xl transition-all disabled:opacity-30 shadow-sm"
              >
                <ArrowUp className="w-5 h-5" />
              </button>
            </div>
          </form>

          {/* Suggestion Cards */}
          <div className="w-full max-w-2xl grid grid-cols-1 sm:grid-cols-2 gap-3 text-left">
            {SUGGESTED_CARDS.map((card, idx) => (
              <button
                key={idx}
                onClick={() => onSendMessage(card.query)}
                className="p-4 bg-white hover:bg-slate-50 border border-slate-200/80 hover:border-slate-300 rounded-2xl transition-all group shadow-sm text-left"
              >
                <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block mb-1">
                  {card.category}
                </span>
                <span className="text-sm font-semibold text-slate-800 group-hover:text-slate-950">
                  {card.title}
                </span>
              </button>
            ))}
          </div>
        </div>
      ) : (
        /* Conversation History */
        <div className="space-y-6 pb-28">
          {messages.map((msg) => {
            const isUser = msg.sender === 'user';
            const isExpanded = expandedDetails[msg.id] || false;

            return (
              <div
                key={msg.id}
                className={`flex flex-col ${isUser ? 'items-end' : 'items-start'} animate-fade-in`}
              >
                <div className={`max-w-2xl rounded-2xl p-6 ${
                  isUser
                    ? 'bg-slate-900 text-white rounded-br-sm shadow-md'
                    : 'bg-white text-slate-900 border border-slate-200/90 rounded-bl-sm shadow-sm'
                }`}>
                  {isUser ? (
                    <div className="text-base font-semibold">{msg.content}</div>
                  ) : (
                    <div>
                      {renderFormattedContent(msg.content)}

                      {/* Clarification Notice */}
                      {msg.clarificationNeeded && (
                        <div className="mt-4 p-4 rounded-xl bg-slate-50 border border-slate-200 text-slate-700 text-xs flex items-start gap-3">
                          <Info className="w-4 h-4 text-slate-500 shrink-0 mt-0.5" />
                          <div>
                            <span className="font-bold text-slate-900">Clarification Request:</span>
                            <p className="mt-1">{msg.clarificationNeeded}</p>
                          </div>
                        </div>
                      )}

                      {/* Subtle Footer Data Source Indicator */}
                      <div className="mt-6 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-400">
                        <span className="flex items-center gap-1.5 font-medium">
                          <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
                          Based on live Monday.com data
                        </span>

                        {(msg.sources?.length || msg.dataQuality) && (
                          <button
                            onClick={() => toggleDetails(msg.id)}
                            className="flex items-center gap-1 text-slate-500 hover:text-slate-800 font-medium transition-colors"
                          >
                            {isExpanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                            <span>{isExpanded ? 'Hide data notes' : 'View data notes'}</span>
                          </button>
                        )}
                      </div>

                      {/* Data Quality Notes Accordion */}
                      {isExpanded && msg.dataQuality && (
                        <div className="mt-3 p-4 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-600 space-y-2 animate-fade-in">
                          {msg.dataQuality.overall_caveats && msg.dataQuality.overall_caveats.length > 0 && (
                            <div>
                              <span className="font-bold text-slate-800 block mb-1">Data Quality Notes:</span>
                              <ul className="list-disc list-inside space-y-1">
                                {msg.dataQuality.overall_caveats.map((c, idx) => (
                                  <li key={idx}>{c}</li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  )}
                </div>

                <span className="text-[11px] text-slate-400 mt-1 px-1">
                  {msg.timestamp}
                </span>
              </div>
            );
          })}

          {isLoading && (
            <div className="flex items-center gap-3 text-slate-500 text-xs p-4 bg-white border border-slate-200 rounded-2xl w-fit shadow-sm animate-fade-in">
              <span className="w-2 h-2 rounded-full bg-slate-900 animate-ping"></span>
              <span className="font-medium">Analyzing live business data...</span>
            </div>
          )}

          <div ref={chatEndRef} />
        </div>
      )}

      {/* Floating Query Bar when conversation is active */}
      {messages.length > 0 && (
        <div className="fixed bottom-6 left-0 right-0 max-w-2xl mx-auto px-4 z-20">
          <form onSubmit={handleSubmit} className="relative flex items-center shadow-xl rounded-2xl bg-white border border-slate-300/80">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask a follow-up business question..."
              disabled={isLoading}
              className="w-full bg-transparent text-slate-900 placeholder-slate-400 text-sm rounded-2xl px-5 py-3.5 pr-12 focus:outline-none"
            />
            <button
              type="submit"
              disabled={!input.trim() || isLoading}
              className="absolute right-2.5 p-2 bg-slate-900 hover:bg-slate-800 text-white rounded-xl transition-all disabled:opacity-30"
            >
              <ArrowUp className="w-4 h-4" />
            </button>
          </form>
        </div>
      )}
    </div>
  );
};
