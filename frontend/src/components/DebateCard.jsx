import React from 'react';

export default function DebateCard({ debate, phase }) {
  if (!debate && phase !== "verdict") return null;

  if (!debate) {
    return (
      <div className="w-full bg-slate-900 border border-slate-800 rounded-xl overflow-hidden mb-6 flex flex-col items-center justify-center h-32">
        <div className="flex items-center gap-3">
          <div className="w-5 h-5 border-2 border-brand-500 border-t-transparent rounded-full animate-spin" />
          <span className="text-sm font-medium text-slate-400">Debate in progress...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full bg-slate-900 border border-slate-800 rounded-xl overflow-hidden mb-6">
      <div className="border-b border-slate-800 p-4 bg-slate-800/30">
        <h3 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
          <svg className="w-4 h-4 text-brand-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8h2a2 2 0 012 2v6a2 2 0 01-2 2h-2v4l-4-4H9a1.994 1.994 0 01-1.414-.586m0 0L11 14h4a2 2 0 002-2V6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2v4l.586-.586z" />
          </svg>
          Multi-Agent Adversarial Debate
        </h3>
      </div>
      
      <div className="flex flex-col md:flex-row divide-y md:divide-y-0 md:divide-x divide-slate-800">
        {/* Optimist */}
        <div className="flex-1 p-5">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-2 h-2 rounded-full bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.5)]"></span>
            <h4 className="text-sm font-bold text-slate-300">Optimist</h4>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed whitespace-pre-wrap">
            {debate.optimist}
          </p>
        </div>

        {/* Skeptic */}
        <div className="flex-1 p-5">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-2 h-2 rounded-full bg-rose-500 shadow-[0_0_8px_rgba(244,63,94,0.5)]"></span>
            <h4 className="text-sm font-bold text-slate-300">Skeptic</h4>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed whitespace-pre-wrap">
            {debate.skeptic}
          </p>
        </div>

        {/* Risk Analyst */}
        <div className="flex-1 p-5">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-2 h-2 rounded-full bg-amber-500 shadow-[0_0_8px_rgba(245,158,11,0.5)]"></span>
            <h4 className="text-sm font-bold text-slate-300">Risk Analyst</h4>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed whitespace-pre-wrap">
            {debate.risk_analyst}
          </p>
        </div>

        {/* Judge */}
        <div className="flex-1 p-5 bg-brand-900/10">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-2 h-2 rounded-full bg-brand-500 shadow-[0_0_8px_rgba(139,92,246,0.5)]"></span>
            <h4 className="text-sm font-bold text-brand-300">Judge Resolved</h4>
          </div>
          
          <div className="space-y-4">
            <div>
              <p className="text-[11px] font-semibold text-emerald-400 uppercase tracking-wider mb-1">Accepted Arguments</p>
              <p className="text-xs text-slate-400 leading-relaxed">
                {debate.accepted_arguments}
              </p>
            </div>
            
            <div>
              <p className="text-[11px] font-semibold text-rose-400 uppercase tracking-wider mb-1">Rejected Arguments</p>
              <p className="text-xs text-slate-400 leading-relaxed">
                {debate.rejected_arguments}
              </p>
            </div>
            
            <div className="pt-2 border-t border-slate-800">
              <p className="text-[11px] font-semibold text-brand-400 uppercase tracking-wider mb-1">Final Reasoning</p>
              <p className="text-sm text-slate-200 leading-relaxed font-medium">
                {debate.final_reasoning}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
