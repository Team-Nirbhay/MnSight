import React from 'react';
import { Database, LoaderCircle, RefreshCw, Wifi } from 'lucide-react';
import { DashboardConnectionState } from '../services/dashboardApi';
import { MineFilter } from '../types';

interface Props { state: DashboardConnectionState; filter: MineFilter; onRetry: () => void; }

export const DataStateBanner: React.FC<Props> = ({ state, filter, onRetry }) => (
  <section className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-[#c7c4d7] bg-white px-3 py-2 text-xs" aria-live="polite">
    <div className="flex items-center gap-2">
      {state.mode === 'loading' ? <LoaderCircle className="h-4 w-4 animate-spin" /> : state.mode === 'live' ? <Wifi className="h-4 w-4 text-emerald-700" /> : <Database className="h-4 w-4 text-amber-700" />}
      <strong>{state.mode === 'loading' ? 'Loading data' : state.mode === 'live' ? 'Live API' : 'Demonstration fallback'}</strong>
      <span className="text-[#565e74]">{state.message}</span>
      {state.mode !== 'live' && (
        <span className="rounded bg-amber-100 px-1.5 py-0.5 font-semibold text-amber-900">Non-authoritative</span>
      )}
    </div>
    <div className="flex items-center gap-3 text-[#565e74]">
      <span className="hidden lg:inline">{filter.mine} · {filter.period}</span>
      <button onClick={onRetry} className="flex items-center gap-1 rounded px-2 py-1 hover:bg-[#eff4ff]" disabled={state.mode === 'loading'}><RefreshCw className="h-3.5 w-3.5" /> Retry</button>
    </div>
  </section>
);
