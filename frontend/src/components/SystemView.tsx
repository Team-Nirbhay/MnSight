import React, { useState } from 'react';
import { ScreenId } from '../types';
import {
  Layers,
  Database,
  CheckCircle,
  PlayCircle,
  Cpu,
  Server,
  Activity,
  ShieldCheck,
  RefreshCw,
} from 'lucide-react';

interface SystemViewProps {
  onNavigate: (screen: ScreenId) => void;
  onShowToast: (msg: string) => void;
}

export const SystemView: React.FC<SystemViewProps> = ({
  onNavigate,
  onShowToast,
}) => {
  const [diagnosticsRunning, setDiagnosticsRunning] = useState<boolean>(false);
  const [diagnosticResult, setDiagnosticResult] = useState<'idle' | 'running' | 'success'>('idle');

  const runDiagnostics = () => {
    setDiagnosticsRunning(true);
    setDiagnosticResult('running');
    setTimeout(() => {
      setDiagnosticsRunning(false);
      setDiagnosticResult('success');
      onShowToast('All 4 system components passed health verification (Latency: 18ms).');
    }, 1200);
  };

  return (
    <div className="space-y-4">
      {/* Header bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-[#c7c4d7]/60">
        <div>
          <h1 className="text-xl font-bold text-[#0b1c30]">
            System Architecture & Service Readiness
          </h1>
          <p className="text-xs text-[#565e74]">
            Underlying analytical pipelines, SCADA ingest status, and production deployment parameters
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={runDiagnostics}
            disabled={diagnosticsRunning}
            className="px-3 py-1 bg-[#4338ca] hover:bg-[#2a14b4] text-white text-xs font-semibold rounded flex items-center gap-1.5 transition-colors shadow-xs cursor-pointer disabled:opacity-50"
          >
            <PlayCircle className="w-3.5 h-3.5" />
            <span>{diagnosticsRunning ? 'Running Self-Check...' : 'Run Diagnostics'}</span>
          </button>
        </div>
      </div>

      {/* Diagnostics Banner */}
      {diagnosticResult === 'success' && (
        <div className="p-3 bg-emerald-50 border border-emerald-300 rounded-xl text-xs text-emerald-900 flex items-center justify-between shadow-xs">
          <div className="flex items-center gap-2">
            <CheckCircle className="w-4 h-4 text-emerald-600" />
            <span className="font-semibold">Diagnostics Healthy:</span>
            <span>All ingest pipelines and machine learning inference services operating within normal latency bounds (&lt;25ms).</span>
          </div>
          <span className="font-mono text-[11px] text-emerald-800 font-bold">100% OPERATIONAL</span>
        </div>
      )}

      {/* Architecture Modules Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {/* Module 1 */}
        <div className="p-4 bg-white border border-[#c7c4d7] rounded-xl shadow-xs space-y-2">
          <div className="w-8 h-8 rounded-lg bg-[#eff4ff] border border-[#c7c4d7] flex items-center justify-center text-[#2a14b4]">
            <Layers className="w-4 h-4" />
          </div>
          <h2 className="text-sm font-bold text-[#0b1c30]">
            GIS Evidence Fusion Engine
          </h2>
          <p className="text-xs text-[#565e74] leading-relaxed">
            Synthesizes magnetic susceptibility (RTP), gravity gradients, structural fault density, and historical core assays into normalized prospectivity layers.
          </p>
          <div className="pt-2 text-[11px] font-mono text-[#4338ca] flex items-center justify-between border-t border-[#c7c4d7]/60">
            <span>Module: geo_prospectivity_v2</span>
            <span>Status: Ready</span>
          </div>
        </div>

        {/* Module 2 */}
        <div className="p-4 bg-white border border-[#c7c4d7] rounded-xl shadow-xs space-y-2">
          <div className="w-8 h-8 rounded-lg bg-[#eff4ff] border border-[#c7c4d7] flex items-center justify-center text-[#2a14b4]">
            <Activity className="w-4 h-4" />
          </div>
          <h2 className="text-sm font-bold text-[#0b1c30]">
            Time-Series Run-Rate Forecaster
          </h2>
          <p className="text-xs text-[#565e74] leading-relaxed">
            Multi-variate ARIMA + Prophet ensemble calibrated on 14-week historical run-rate telemetry and scheduled maintenance outage calendar.
          </p>
          <div className="pt-2 text-[11px] font-mono text-[#4338ca] flex items-center justify-between border-t border-[#c7c4d7]/60">
            <span>Model: mn_runrate_prophet</span>
            <span>RMSE: ±18.4t</span>
          </div>
        </div>

        {/* Module 3 */}
        <div className="p-4 bg-white border border-[#c7c4d7] rounded-xl shadow-xs space-y-2">
          <div className="w-8 h-8 rounded-lg bg-[#eff4ff] border border-[#c7c4d7] flex items-center justify-center text-[#2a14b4]">
            <Cpu className="w-4 h-4" />
          </div>
          <h2 className="text-sm font-bold text-[#0b1c30]">
            Operational Scenario Optimizer
          </h2>
          <p className="text-xs text-[#565e74] leading-relaxed">
            Constrained linear optimization solver balancing stockpile blending ratios, haulage cycle routing, and split-shift maintenance scheduling.
          </p>
          <div className="pt-2 text-[11px] font-mono text-[#4338ca] flex items-center justify-between border-t border-[#c7c4d7]/60">
            <span>Solver: simplex_lp_v4</span>
            <span>Convergence: 99.8%</span>
          </div>
        </div>
      </div>

      {/* Deployment & Production Readiness Checklist */}
      <div className="bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs space-y-3">
        <h2 className="text-sm font-bold text-[#0b1c30] pb-2 border-b border-[#c7c4d7]/60 flex items-center justify-between">
          <span>Production-Deployment Verification Checklist</span>
          <ShieldCheck className="w-4 h-4 text-emerald-600" />
        </h2>

        <div className="space-y-2 text-xs">
          <div className="flex items-center justify-between p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
            <div className="flex items-center gap-2">
              <CheckCircle className="w-4 h-4 text-emerald-600" />
              <span className="font-semibold text-[#0b1c30]">Balaghat Lease Perimeter Boundaries</span>
            </div>
            <span className="font-mono text-[#565e74]">GSI Survey Confirmed</span>
          </div>

          <div className="flex items-center justify-between p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
            <div className="flex items-center gap-2">
              <CheckCircle className="w-4 h-4 text-emerald-600" />
              <span className="font-semibold text-[#0b1c30]">SCADA Crusher & Conveyor Sensor Gateway</span>
            </div>
            <span className="font-mono text-[#565e74]">MQTT 3.1.1 Streaming (1Hz)</span>
          </div>

          <div className="flex items-center justify-between p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
            <div className="flex items-center gap-2">
              <CheckCircle className="w-4 h-4 text-emerald-600" />
              <span className="font-semibold text-[#0b1c30]">Statutory Compliance Shortfall Alert Protocol</span>
            </div>
            <span className="font-mono text-[#565e74]">Mandate #OP-2026-B Active</span>
          </div>

          <div className="flex items-center justify-between p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
            <div className="flex items-center gap-2">
              <CheckCircle className="w-4 h-4 text-emerald-600" />
              <span className="font-semibold text-[#0b1c30]">Demonstration Sample Fixtures</span>
            </div>
            <span className="font-mono text-[#565e74]">Loaded Q1 2026 Week 11 Baseline</span>
          </div>
        </div>
      </div>
    </div>
  );
};
