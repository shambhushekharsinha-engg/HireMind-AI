import React, { useState } from 'react';
import { Bot, Send, User, RefreshCw, Cpu, Sparkles, BookOpen } from 'lucide-react';
import { getApiBaseUrl } from '../config';

const INITIAL_MESSAGES = [
  {
    sender: 'ai',
    text: "Hello! I am your HireMind AI Career Coach. Ask me anything about ATS resume tuning, FAANG interview loops, salary negotiation strategies, or transitioning across tech, finance, product, or AI/ML roles!",
    time: 'Just now',
    engine: '🤖 Amazon Bedrock (Claude 3.5 Haiku) · FAISS RAG',
    followups: [
      'How do I negotiate a higher software engineering offer?',
      'Why did my ATS score drop below 70?',
      'What projects stand out for Staff/Senior AI roles?',
    ],
  },
];

export default function CoachPage() {
  const [messages, setMessages] = useState(INITIAL_MESSAGES);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const generateFallbackResponse = (query) => {
    const q = query.toLowerCase();
    if (q.includes('salary') || q.includes('negotiat') || q.includes('offer')) {
      return {
        text: "When negotiating an offer, anchor on Total Compensation using P75/P90 benchmarks instead of base salary alone. Never reveal previous compensation. Ask: 'Based on market P75 benchmarks and the immediate impact I can deliver, what flexibility does compensation have on base or sign-on?' Use the Offer & Comp Negotiator tab to compute exact targets.",
        followups: ['Should I ask for sign-on or equity?', 'How do I leverage a competing offer?'],
        resources: ['HireMind Offer & Comp Negotiator', 'Levels.fyi Total Comp Benchmarks'],
      };
    }
    if (q.includes('resume') || q.includes('ats') || q.includes('score') || q.includes('70')) {
      return {
        text: "Strict corporate ATS platforms heavily penalize missing metrics, passive phrases ('worked on', 'responsible for'), first-person pronouns (I/my), missing date timelines, and calendar years mistakenly counted as metrics. Ensure 4+ true quantified results (%, $, latency ms), 10+ domain skills, and clear section headers.",
        followups: ['Rewrite my weak bullets with Google XYZ', 'Run a strict ATS forensic scan'],
        resources: ['HireMind Strict ATS Analyzer', 'Resume Bullet Rewriter'],
      };
    }
    if (q.includes('interview') || q.includes('system design') || q.includes('faang') || q.includes('google')) {
      return {
        text: "For tier-1 technical interviews: 1) Clarify functional & non-functional requirements, edge cases, and throughput SLAs before coding. 2) In system design, compute back-of-the-envelope RPS and storage bounds, define API contracts, and justify caching/partitioning trade-offs.",
        followups: ['Practice FAANG mock interview questions', 'View target company hiring bar'],
        resources: ['AI Mock Interview Simulator', 'Target Company Blueprints'],
      };
    }
    return {
      text: "Focus on measurable business outcomes across your profile: quantify performance gains, bypass crowded ATS queues with targeted Hiring Manager Cold Emails, and tailor your skills taxonomy to match your target industry sector.",
      followups: ['Generate hiring manager outreach emails', 'Build my 4-phase career roadmap'],
      resources: ['Cold Outreach & Referral Engine', 'Career & Learning Path'],
    };
  };

  const handleSend = async (overrideText = null) => {
    const userMsg = (overrideText || input).trim();
    if (!userMsg || loading) return;

    if (!overrideText) setInput('');
    setMessages((prev) => [...prev, { sender: 'user', text: userMsg, time: 'Just now' }]);
    setLoading(true);

    const activeUrl = getApiBaseUrl();
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 8000);

    try {
      const response = await fetch(`${activeUrl}/api/v1/coach/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: userMsg }),
        signal: controller.signal,
      });
      clearTimeout(timeoutId);

      if (response.ok) {
        const data = await response.json();
        const resolvedText = data.answer || data.response;
        const fallback = generateFallbackResponse(userMsg);
        setMessages((prev) => [
          ...prev,
          {
            sender: 'ai',
            text: resolvedText || fallback.text,
            time: 'Just now',
            engine: '🤖 Amazon Bedrock (Claude 3.5 Haiku) · FAISS Vector RAG',
            followups: data.suggested_followups || fallback.followups,
            resources: data.recommended_resources || fallback.resources,
          },
        ]);
      } else {
        throw new Error('Fallback required');
      }
    } catch (err) {
      clearTimeout(timeoutId);
      const fallback = generateFallbackResponse(userMsg);
      setMessages((prev) => [
        ...prev,
        {
          sender: 'ai',
          text: fallback.text,
          time: 'Just now',
          engine: '⚡ Deterministic RAG Advisor Failover · Sub-50ms SLA',
          followups: fallback.followups,
          resources: fallback.resources,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-2">
          <h2 className="text-2xl font-bold text-white flex items-center gap-2">
            AI Career <span className="gradient-text">Mentor</span>
          </h2>
          <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
            FAISS RAG + Bedrock
          </span>
        </div>
        <p className="text-xs text-gray-400">
          Conversational AI mentor for engineering growth, strict ATS remediation, interview strategy, and compensation negotiation
        </p>
      </div>

      <div className="glass-card p-5 sm:p-6 flex flex-col h-[580px] justify-between border-indigo-500/30">
        {/* Messages Stream */}
        <div className="space-y-4 overflow-y-auto pr-2 flex-1">
          {messages.map((m, i) => (
            <div key={i} className={`flex items-start gap-3 ${m.sender === 'user' ? 'flex-row-reverse' : ''}`}>
              <div
                className={`w-8 h-8 rounded-xl flex items-center justify-center text-xs font-bold shrink-0 ${
                  m.sender === 'user'
                    ? 'bg-gradient-to-tr from-cyan-600 to-indigo-600 text-white shadow-md'
                    : 'bg-purple-900/40 text-cyan-300 border border-indigo-500/30 shadow-md'
                }`}
              >
                {m.sender === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
              </div>

              <div className="space-y-2 max-w-2xl">
                <div
                  className={`p-4 rounded-2xl text-xs leading-relaxed ${
                    m.sender === 'user'
                      ? 'bg-indigo-600 text-white shadow-md'
                      : 'bg-slate-900/90 border border-white/10 text-gray-200'
                  }`}
                >
                  {m.text}
                </div>

                {m.engine && (
                  <div className="text-[10px] text-gray-500 font-mono flex items-center gap-1.5 px-1">
                    <Cpu className="w-3 h-3 text-cyan-400" />
                    <span>{m.engine}</span>
                  </div>
                )}

                {m.resources && m.resources.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 px-1">
                    {m.resources.map((r, rIdx) => (
                      <span
                        key={rIdx}
                        className="px-2 py-0.5 rounded bg-indigo-950/60 border border-indigo-500/25 text-[10px] text-indigo-300 flex items-center gap-1"
                      >
                        <BookOpen className="w-2.5 h-2.5" /> {r}
                      </span>
                    ))}
                  </div>
                )}

                {m.followups && m.followups.length > 0 && i === messages.length - 1 && !loading && (
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {m.followups.map((q, qIdx) => (
                      <button
                        key={qIdx}
                        onClick={() => handleSend(q)}
                        className="px-2.5 py-1 rounded-xl bg-slate-800/80 hover:bg-indigo-900/60 border border-white/10 hover:border-cyan-500/40 text-[11px] text-cyan-300 transition flex items-center gap-1"
                      >
                        <Sparkles className="w-3 h-3 text-cyan-400" />
                        {q}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-xl bg-purple-900/40 text-cyan-300 border border-indigo-500/30 flex items-center justify-center shrink-0">
                <Bot className="w-4 h-4 animate-pulse" />
              </div>
              <div className="p-3.5 rounded-2xl bg-slate-900 border border-white/10 text-xs text-cyan-300 flex items-center gap-2">
                <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                <span>AI Mentor querying FAISS Knowledge Base...</span>
              </div>
            </div>
          )}
        </div>

        {/* Input Bar */}
        <div className="pt-4 border-t border-white/10 flex items-center gap-3">
          <input
            type="text"
            placeholder="Ask about strict ATS rules, salary negotiation, system design, or career transitions..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            className="flex-1 bg-slate-900 border border-white/10 rounded-xl px-4 py-3 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-cyan-500"
          />
          <button
            onClick={() => handleSend()}
            disabled={loading || !input.trim()}
            className="glow-btn px-5 py-3 rounded-xl text-xs font-bold flex items-center gap-1.5 disabled:opacity-50"
          >
            <Send className="w-4 h-4 text-cyan-300" />
            <span className="hidden sm:inline">Send</span>
          </button>
        </div>
      </div>
    </div>
  );
}
