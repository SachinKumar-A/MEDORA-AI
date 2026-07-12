import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Bot, Send, X, Sparkles } from 'lucide-react';
import { apiFetch } from '../lib/api';

interface ChatMsg {
  role: 'user' | 'assistant';
  content: string;
  source?: string;
  timestamp?: string;
}

const WELCOME: ChatMsg = {
  role: 'assistant',
  content:
    "I'm MedBot — your clinical support assistant. Ask me about drug dosing, " +
    'differentials, guideline summaries, lab interpretation, or anything about ' +
    'a case in your queue. Decision support only — final judgment is yours.',
};

export const MedBotAssistant: React.FC = () => {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMsg[]>([WELCOME]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' });
  }, [messages, loading, open]);

  const send = async () => {
    const q = input.trim();
    if (!q || loading) return;
    setInput('');
    const history: ChatMsg[] = [...messages, { role: 'user', content: q }];
    setMessages(history);
    setLoading(true);
    try {
      const data = await apiFetch<{ reply: string; source: string; timestamp: string }>(
        '/api/doctor-portal/assistant',
        {
          method: 'POST',
          body: {
            // Skip the local welcome message; send real turns only
            messages: history.filter(m => m !== WELCOME).map(m => ({ role: m.role, content: m.content })),
          },
        },
      );
      setMessages(prev => [...prev, { role: 'assistant', content: data.reply, source: data.source, timestamp: data.timestamp }]);
    } catch (err: any) {
      setMessages(prev => [...prev, { role: 'assistant', content: '⚠️ ' + (err.message || 'Request failed — try again.') }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      {/* Floating toggle (bottom-left; emergency FAB owns bottom-right) */}
      <div className="fixed bottom-6 left-6 z-40">
        <motion.button
          onClick={() => setOpen(v => !v)}
          whileHover={{ scale: 1.06 }}
          whileTap={{ scale: 0.95 }}
          className="h-13 w-13 p-3.5 rounded-2xl bg-primary text-white shadow-glow-primary flex items-center justify-center"
          title="MedBot — clinical support assistant"
        >
          {open ? <X size={22} /> : <Bot size={22} />}
        </motion.button>
      </div>

      {/* Chat panel */}
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.97 }}
            transition={{ duration: 0.2 }}
            className="fixed bottom-24 left-6 z-40 w-[min(400px,calc(100vw-3rem))] h-[520px] max-h-[70vh] bg-white dark:bg-dark-card border border-light-border dark:border-dark-border rounded-3xl shadow-2xl flex flex-col overflow-hidden"
          >
            {/* Header */}
            <div className="flex items-center justify-between px-4 py-3 border-b border-light-border dark:border-dark-border bg-primary/5">
              <div className="flex items-center gap-2.5">
                <div className="h-8 w-8 rounded-xl bg-primary flex items-center justify-center text-white">
                  <Bot size={16} />
                </div>
                <div>
                  <div className="text-sm font-black text-light-text dark:text-dark-text">MedBot</div>
                  <div className="text-[10px] text-light-muted dark:text-dark-muted flex items-center gap-1">
                    <Sparkles size={10} className="text-primary" /> Clinical support · decision aid only
                  </div>
                </div>
              </div>
              <button
                onClick={() => setMessages([WELCOME])}
                className="text-[10px] font-bold text-light-muted dark:text-dark-muted hover:text-critical transition-colors uppercase"
              >
                Clear
              </button>
            </div>

            {/* Messages */}
            <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-3">
              {messages.map((m, i) => (
                <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div
                    className={`max-w-[85%] px-3.5 py-2.5 rounded-2xl text-xs leading-relaxed whitespace-pre-wrap ${
                      m.role === 'user'
                        ? 'bg-primary text-white rounded-br-md'
                        : 'bg-slate-100 dark:bg-slate-800 text-light-text dark:text-dark-text rounded-bl-md'
                    }`}
                  >
                    {m.content}
                    {m.source && (
                      <div className={`text-[9px] mt-1.5 ${m.role === 'user' ? 'text-white/60' : 'text-light-muted dark:text-dark-muted'}`}>
                        {m.source}{m.timestamp ? ` · ${m.timestamp}` : ''}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {loading && (
                <div className="flex justify-start">
                  <div className="bg-slate-100 dark:bg-slate-800 px-3.5 py-2.5 rounded-2xl rounded-bl-md text-xs text-light-muted dark:text-dark-muted flex items-center gap-1.5">
                    <span className="h-1.5 w-1.5 rounded-full bg-primary animate-bounce" style={{ animationDelay: '0ms' }} />
                    <span className="h-1.5 w-1.5 rounded-full bg-primary animate-bounce" style={{ animationDelay: '120ms' }} />
                    <span className="h-1.5 w-1.5 rounded-full bg-primary animate-bounce" style={{ animationDelay: '240ms' }} />
                  </div>
                </div>
              )}
            </div>

            {/* Input */}
            <div className="p-3 border-t border-light-border dark:border-dark-border flex gap-2">
              <input
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); } }}
                placeholder="e.g. Max daily dose of metformin in CKD stage 3?"
                className="flex-1 text-xs px-3.5 py-2.5 rounded-xl border border-light-border dark:border-dark-border bg-slate-50 dark:bg-slate-900/40 text-light-text dark:text-dark-text outline-none focus:ring-2 focus:ring-primary"
              />
              <button
                onClick={send}
                disabled={loading || !input.trim()}
                className="h-9 w-9 rounded-xl bg-primary text-white flex items-center justify-center disabled:opacity-40 hover:opacity-90 transition-opacity"
              >
                <Send size={15} />
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
};
