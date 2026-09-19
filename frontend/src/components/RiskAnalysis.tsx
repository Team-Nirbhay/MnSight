import React, { useEffect, useState } from 'react';
import { SHORTFALL_RISK_MATRIX } from '../data/mockData';
import { FALLBACK_SHORTFALL } from '../data/contractFallback';
import { ScreenId, ShortfallResult } from '../types';
import { loadShortfallRisk } from '../services/dashboardApi';
import { ContentState } from './ContentState';
import { downloadFile, rowsToCsv, rowsToExcelHtml } from '../utils/fileExport';
import {
  AlertTriangle,
  ShieldAlert,
  Sliders,
  CheckCircle,
  FileCheck,
  Download,
  Clock,
  ArrowRight,
} from 'lucide-react';

interface RiskAnalysisProps {
  onNavigate: (screen: ScreenId) => void;
  onShowToast: (msg: string) => void;
  riskAcknowledged: boolean;
  onRiskAcknowledged: (acknowledged: boolean) => void;
  mineId: string | null;
}

export const RiskAnalysis: React.FC<RiskAnalysisProps> = ({
  onNavigate,
  onShowToast,
  riskAcknowledged,
  onRiskAcknowledged,
  mineId,
}) => {
  const [selectedStage, setSelectedStage] = useState<string>('Week 12 (Immediate)');
  const [contractRisk, setContractRisk] = useState<ShortfallResult>(FALLBACK_SHORTFALL);
  const [contractMode, setContractMode] = useState<'live' | 'demo'>('demo');
  const [contractError, setContractError] = useState<string | null>(null);

  useEffect(() => {
    if (!mineId) return;
    let active = true;
    setContractError(null);
    void loadShortfallRisk(mineId)
      .then((result) => {
        if (!active) return;
        setContractRisk(result.data);
        setContractMode(result.mode);
      })
      .catch((error: Error) => active && setContractError(error.message));
    return () => { active = false; };
  }, [mineId]);

  const handleAcknowledge = () => {
    onRiskAcknowledged(!riskAcknowledged);
    onShowToast(
      !riskAcknowledged
        ? 'Risk Alert acknowledged by Operational Planner. Recorded in audit log.'
        : 'Risk Alert acknowledgment reset.'
    );
  };

  const riskHeaders = ['Mine', 'Period', 'Window', 'Bottleneck Stage', 'Projected Deficit', 'Failure Mode', 'Risk Severity', 'Mitigation Status'];
  const riskRows = SHORTFALL_RISK_MATRIX.map((row) => [
    'Balaghat Block-7', 'Q1 2026 / Week 11-12', row.window,
    row.stage, row.gap, row.failureMode, row.severity, row.mitigationStatus,
  ]);

  const handleExportRiskCSV = () => {
    downloadFile(rowsToCsv(riskHeaders, riskRows), 'Balaghat_Shortfall_Risk_Audit.csv', 'text/csv;charset=utf-8');
    onShowToast('Exported shortfall-risk audit as CSV.');
  };

  const handleExportRiskExcel = () => {
    downloadFile(rowsToExcelHtml(riskHeaders, riskRows), 'Balaghat_Shortfall_Risk_Audit.xls', 'application/vnd.ms-excel;charset=utf-8');
    onShowToast('Exported shortfall-risk audit for Excel.');
  };

  return (
    <div className="space-y-4">
      <section className="bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs space-y-3" aria-label="MVP shortfall API contract">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h1 className="text-sm font-semibold text-[#0b1c30]">Contract Shortfall Risk - {mineId ?? 'Mine not registered'}</h1>
            <p className="text-xs text-[#565e74]">Exact mnsight_io response shape | schema {contractRisk.schema_version}</p>
          </div>
          <span className={`rounded px-2 py-1 text-[10px] font-bold ${contractMode === 'live' ? 'bg-emerald-100 text-emerald-900' : 'bg-amber-100 text-amber-900'}`}>{contractMode === 'live' ? 'LIVE API' : 'DEMO FALLBACK'}</span>
        </div>
        {contractMode !== 'live' && (
          <div className="rounded border border-amber-300 bg-amber-50 px-3 py-2 text-[11px] text-amber-900">
            Demo mode is active: this risk output is sample data only and is not used as an operational risk signal.
          </div>
        )}
        {!mineId ? (
          <ContentState type="empty" title="Mine ID not registered" message="Only pilot mine M01 is confirmed. Other mine names are not hard-coded." />
        ) : contractError ? (
          <ContentState type="error" message={contractError} />
        ) : contractRisk.status === null || contractRisk.target === null || contractRisk.forecast === null || contractRisk.shortfall === null ? (
          <ContentState type="empty" title="Risk unavailable - insufficient data" message="The API returned null risk fields. MnSight does not assume LOW risk." />
        ) : (
          <div className="grid grid-cols-2 md:grid-cols-5 gap-2 text-xs">
            <div className="rounded bg-[#f8f9ff] p-3"><span className="text-[#565e74] block">Target</span><b className="font-mono">{contractRisk.target.toLocaleString()} tonnes/day</b></div>
            <div className="rounded bg-[#f8f9ff] p-3"><span className="text-[#565e74] block">Forecast</span><b className="font-mono">{contractRisk.forecast.toLocaleString()} tonnes/day</b></div>
            <div className="rounded bg-red-50 p-3"><span className="text-red-800 block">Shortfall</span><b className="font-mono text-red-700">{contractRisk.shortfall.toLocaleString()} tonnes/day</b></div>
            <div className="rounded bg-[#f8f9ff] p-3"><span className="text-[#565e74] block">Risk</span><b>{contractRisk.risk_level ?? 'Unavailable'}</b></div>
            <div className="rounded bg-[#f8f9ff] p-3"><span className="text-[#565e74] block">Probability</span><b>{contractRisk.shortfall_probability === null ? 'Not provided' : `${Math.round(contractRisk.shortfall_probability * 100)}%`}</b></div>
            <div className="col-span-2 md:col-span-5 rounded border border-[#c7c4d7] p-3"><span className="text-[#565e74]">Drivers: </span>{contractRisk.drivers.length ? contractRisk.drivers.join(', ') : 'Not provided'}</div>
          </div>
        )}
      </section>
      {mineId && contractRisk.status !== null && contractRisk.target !== null && contractRisk.forecast !== null && contractRisk.shortfall !== null && (
        <>
      {/* Critical Risk Alert Banner */}
      <div className="p-3.5 bg-red-50/90 border border-red-300 rounded-xl flex items-start justify-between gap-3 shadow-xs">
        <div className="flex items-start gap-3">
          <div className="w-8 h-8 rounded-lg bg-red-100 border border-red-300 flex items-center justify-center shrink-0 mt-0.5">
            <ShieldAlert className="w-5 h-5 text-red-700 animate-pulse" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-red-950 flex items-center gap-2">
              <span>ELEVATED SHORTFALL RISK DETECTED — CRITICAL ATTENTION REQUIRED</span>
              <span className="text-[11px] font-mono bg-red-200 text-red-900 px-2 py-0.5 rounded font-bold">
                Level 1 Escalation
              </span>
            </h2>
            <p className="text-xs text-red-900 mt-1 leading-relaxed">
              Deterministic production run-rate simulation reveals primary jaw crusher maintenance compounding haul road drainage degradation, generating an unmitigated <strong>-130 tonne (-13.0%)</strong> shortfall in Week 12 against the statutory 1,000t quota.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <button
            onClick={handleAcknowledge}
            className={`px-3 py-1.5 rounded text-xs font-semibold flex items-center gap-1.5 transition-colors cursor-pointer ${
              riskAcknowledged
                ? 'bg-emerald-100 text-emerald-900 border border-emerald-300'
                : 'bg-red-700 text-white hover:bg-red-800'
            }`}
          >
            <CheckCircle className="w-3.5 h-3.5" />
            <span>{riskAcknowledged ? 'Acknowledged' : 'Acknowledge Alert'}</span>
          </button>
        </div>
      </div>

      {/* Top 5 Metric Cards */}
      <section
        aria-label="Risk Metrics Summary"
        className="bg-white border border-[#c7c4d7] rounded-xl grid grid-cols-2 md:grid-cols-5 divide-y md:divide-y-0 md:divide-x divide-[#c7c4d7]/60 shadow-xs"
      >
        <div className="p-4 flex flex-col justify-between">
          <span className="text-xs text-[#565e74]">Production Target</span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-[#0b1c30]">1,000</span>
            <span className="text-xs text-[#565e74]">tonnes</span>
          </div>
          <div className="mt-1 text-xs text-[#565e74]">Weekly Statutory Quota</div>
        </div>

        <div className="p-4 flex flex-col justify-between">
          <span className="text-xs text-[#565e74]">Forecast Throughput</span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-[#2a14b4]">870</span>
            <span className="text-xs text-[#565e74]">tonnes</span>
          </div>
          <div className="mt-1 text-xs text-[#565e74]">Week 12 Projected Run-rate</div>
        </div>

        <div className="p-4 flex flex-col justify-between bg-red-50/70 border-l border-red-100">
          <span className="text-xs text-red-900 font-medium">Estimated Deficit</span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-red-700">-130</span>
            <span className="text-xs text-red-800">tonnes</span>
          </div>
          <div className="mt-1 text-xs text-red-700 font-mono font-semibold">
            -13.0% below threshold
          </div>
        </div>

        <div className="p-4 flex flex-col justify-between">
          <span className="text-xs text-[#565e74]">Risk Status</span>
          <div className="mt-1">
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded bg-[#ffdad6] text-[#93000a] text-xs font-bold font-mono">
              <span className="w-2 h-2 rounded-full bg-[#ba1a1a] animate-pulse"></span>
              Critical High (Rose)
            </span>
          </div>
          <div className="mt-1 text-xs text-[#565e74]">Requires mitigation action</div>
        </div>

        <div className="p-4 col-span-2 md:col-span-1 flex flex-col justify-between">
          <span className="text-xs text-[#565e74]">Model Confidence</span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-base font-bold text-amber-800">Not validated</span>
          </div>
          <div className="mt-1 text-xs text-[#565e74]">Awaiting evaluated model output</div>
        </div>
      </section>

      {/* Target-Coverage Breakdown & Operational Quota Bar */}
      <section className="bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-sm font-semibold text-[#0b1c30]">
              Target-Coverage Breakdown & Operational Quota
            </h3>
            <p className="text-xs text-[#565e74]">
              Week 12 Projected Supply Composition vs. 1,000 Tonne Statutory Benchmark
            </p>
          </div>

          <div className="flex items-center gap-3 text-xs">
            <div className="flex items-center gap-1.5">
              <span className="w-3 h-3 rounded bg-[#4338ca] inline-block"></span>
              <span className="text-[#0b1c30] font-medium">Secured Production (870t • 87%)</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="w-3 h-3 rounded bg-red-100 border border-red-300 striped-deficit-pattern inline-block"></span>
              <span className="text-red-700 font-semibold">Unsecured Deficit (130t • 13%)</span>
            </div>
          </div>
        </div>

        {/* Dual-Segmented Progress Visualization */}
        <div className="space-y-1.5">
          <div className="w-full h-8 bg-slate-100 rounded-lg overflow-hidden flex border border-[#c7c4d7] relative">
            {/* 87% Secured Production */}
            <div
              className="h-full bg-[#4338ca] flex items-center justify-between px-3 text-white font-mono text-xs font-semibold"
              style={{ width: '87%' }}
            >
              <span>870 Tonnes Secured</span>
              <span>87.0%</span>
            </div>

            {/* 13% Deficit Zone */}
            <div
              className="h-full striped-deficit-pattern border-l border-red-300 flex items-center justify-center px-2 text-red-800 font-mono text-xs font-bold"
              style={{ width: '13%' }}
            >
              <span>-130t</span>
            </div>

            {/* Target 1,000t Benchmark Flag */}
            <div className="absolute right-0 top-0 bottom-0 w-1 bg-red-600"></div>
          </div>

          <div className="flex justify-between text-[11px] font-mono text-[#565e74]">
            <span>0 tonnes</span>
            <span>500 tonnes (50%)</span>
            <span>870 tonnes (Current Run-rate)</span>
            <span className="text-red-700 font-bold">1,000 tonnes (Quota Benchmark)</span>
          </div>
        </div>

        {/* Supply Source Breakdown Chips */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 pt-2 text-xs">
          <div className="p-2.5 rounded-lg bg-[#f8f9ff] border border-[#c7c4d7]/60">
            <span className="text-[#565e74] block">Base Open-Pit Extraction:</span>
            <div className="flex items-baseline justify-between mt-1">
              <span className="font-mono font-bold text-base text-[#0b1c30]">620 tonnes</span>
              <span className="text-emerald-800 font-semibold font-mono">71.3% of total</span>
            </div>
            <span className="text-[11px] text-[#565e74] block mt-0.5">West Cut Bench 3 & 4</span>
          </div>

          <div className="p-2.5 rounded-lg bg-[#f8f9ff] border border-[#c7c4d7]/60">
            <span className="text-[#565e74] block">Stockpile Reclaim & Blending:</span>
            <div className="flex items-baseline justify-between mt-1">
              <span className="font-mono font-bold text-base text-[#0b1c30]">250 tonnes</span>
              <span className="text-[#4338ca] font-semibold font-mono">28.7% of total</span>
            </div>
            <span className="text-[11px] text-[#565e74] block mt-0.5">Surface Yard A buffer</span>
          </div>

          <div className="p-2.5 rounded-lg bg-red-50/60 border border-red-200">
            <span className="text-red-900 font-medium block">Net Target Gap to Quota:</span>
            <div className="flex items-baseline justify-between mt-1">
              <span className="font-mono font-bold text-base text-red-700">-130 tonnes</span>
              <span className="text-red-700 font-semibold font-mono">13.0% deficit</span>
            </div>
            <span className="text-[11px] text-red-800 block mt-0.5">Actionable mitigation required</span>
          </div>
        </div>
      </section>

      {/* Weekly Shortfall Screening Matrix Table */}
      <section className="bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs space-y-3">
        <div className="flex items-center justify-between pb-2 border-b border-[#c7c4d7]/60">
          <div>
            <h3 className="text-sm font-semibold text-[#0b1c30]">
              Weekly Shortfall Screening Matrix (Weeks 12 to 15)
            </h3>
            <p className="text-xs text-[#565e74]">
              Multiphase operational bottleneck evaluation across crushing, haulage, shaft, and plant circuits
            </p>
          </div>
          <button
            onClick={handleExportRiskCSV}
            type="button"
            className="px-2.5 py-1 bg-white border border-[#c7c4d7] hover:bg-[#eff4ff] text-xs font-medium rounded flex items-center gap-1.5 transition-colors text-[#0b1c30] cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-[#565e74]" />
            <span>Audit CSV</span>
          </button>
          <button
            onClick={handleExportRiskExcel}
            type="button"
            className="px-2.5 py-1 bg-white border border-[#c7c4d7] hover:bg-[#eff4ff] text-xs font-medium rounded flex items-center gap-1.5 transition-colors text-[#0b1c30] cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-[#565e74]" />
            <span>Audit Excel</span>
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-[#c7c4d7] bg-[#f8f9ff] text-[#565e74]">
                <th className="py-2.5 px-3 font-semibold">Operating Window</th>
                <th className="py-2.5 px-3 font-semibold">Bottleneck Stage</th>
                <th className="py-2.5 px-3 font-semibold">Projected Deficit</th>
                <th className="py-2.5 px-3 font-semibold">Failure Mode / Root Cause</th>
                <th className="py-2.5 px-3 font-semibold">Risk Severity</th>
                <th className="py-2.5 px-3 font-semibold">Mitigation Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#c7c4d7]/50">
              {SHORTFALL_RISK_MATRIX.map((row) => (
                <tr
                  key={row.window}
                  onClick={() => setSelectedStage(row.window)}
                  className={`hover:bg-[#eff4ff] cursor-pointer transition-colors ${
                    row.window === selectedStage ? 'bg-[#eff4ff]/70 font-medium' : ''
                  }`}
                >
                  <td className="py-3 px-3 font-mono font-bold text-[#0b1c30]">
                    {row.window}
                  </td>
                  <td className="py-3 px-3 text-[#0b1c30] font-semibold">
                    {row.stage}
                  </td>
                  <td className="py-3 px-3 font-mono font-bold text-red-700">
                    {row.gap}
                  </td>
                  <td className="py-3 px-3 text-[#464554] max-w-md">
                    {row.failureMode}
                  </td>
                  <td className="py-3 px-3">
                    <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-[11px] font-bold ${row.severityColor}`}>
                      <span className={`w-1.5 h-1.5 rounded-full ${row.statusDot}`}></span>
                      {row.severity}
                    </span>
                  </td>
                  <td className="py-3 px-3">
                    <span className="text-xs font-medium text-[#0b1c30]">
                      {row.mitigationStatus}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Bottom Split: Qualitative Factors + Operational Sign-off Box */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Qualitative Contributing Factors (7 cols) */}
        <div className="lg:col-span-7 bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs space-y-3">
          <h3 className="text-sm font-semibold text-[#0b1c30] pb-2 border-b border-[#c7c4d7]/60">
            Qualitative Compounding Factors
          </h3>

          <div className="space-y-2 text-xs">
            <div className="p-2.5 rounded-lg bg-[#f8f9ff] border border-[#c7c4d7]/60">
              <span className="font-semibold text-[#0b1c30] block">
                1. Single-Block Crusher Maintenance Scheduling
              </span>
              <p className="text-[#565e74] mt-0.5 leading-relaxed">
                Executing a continuous 18-hour liner overhaul on Crusher #2 during daytime shifts eliminates primary ore processing without secondary circuit bypass, leaving zero buffer.
              </p>
            </div>

            <div className="p-2.5 rounded-lg bg-[#f8f9ff] border border-[#c7c4d7]/60">
              <span className="font-semibold text-[#0b1c30] block">
                2. Run-of-Mine Feed Moisture Saturation (8.5%)
              </span>
              <p className="text-[#565e74] mt-0.5 leading-relaxed">
                Surface runoff from recent monsoon precipitation has increased fines cohesion, causing intermittent chute clogging and reducing vibratory grizzly feed velocity by 18%.
              </p>
            </div>

            <div className="p-2.5 rounded-lg bg-[#f8f9ff] border border-[#c7c4d7]/60">
              <span className="font-semibold text-[#0b1c30] block">
                3. Heavy Haul Fleet Turnaround Delay (+8.5 min/cycle)
              </span>
              <p className="text-[#565e74] mt-0.5 leading-relaxed">
                Ramp road regrading near Pit South reduces safe haul truck transit speed, lengthening round-trip cycles and leaving the primary feed hopper periodically starved.
              </p>
            </div>
          </div>
        </div>

        {/* Operational Review & Action Box (5 cols) */}
        <div className="lg:col-span-5 bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center justify-between pb-2 border-b border-[#c7c4d7]/60">
              <h3 className="text-sm font-semibold text-[#0b1c30] flex items-center gap-1.5">
                <FileCheck className="w-4 h-4 text-[#4338ca]" />
                Compliance & Sign-off Requirement
              </h3>
              <span className="text-[10px] font-mono bg-indigo-50 text-[#4338ca] border border-[#c7c4d7] px-1.5 py-0.5 rounded font-bold">
                Mandate #OP-2026-B
              </span>
            </div>

            <p className="mt-2 text-xs text-[#565e74] leading-relaxed">
              Standard operating procedures dictate that any projected shortfall exceeding 10% of statutory weekly quota requires formal submission of a compensatory mitigation plan to the Mine Controller within 36 hours.
            </p>

            <div className="mt-3 p-3 rounded-lg bg-[#eff4ff] border border-[#c7c4d7]/70 space-y-1 text-xs">
              <div className="flex items-center justify-between">
                <span className="text-[#565e74]">Shift Plan Lock Deadline:</span>
                <span className="font-mono font-bold text-[#ba1a1a] flex items-center gap-1">
                  <Clock className="w-3 h-3" /> T-minus 36h 14m
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-[#565e74]">Recommended Strategy:</span>
                <span className="font-bold text-[#2a14b4]">Scenario A (High-Grade Blend)</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-[#565e74]">Recoverable Deficit:</span>
                <span className="font-mono font-bold text-emerald-800">+40 tonnes</span>
              </div>
            </div>
          </div>

          <div className="pt-2 border-t border-[#c7c4d7]/60 space-y-2">
            <button
              onClick={() => onNavigate('recommendations')}
              className="w-full py-2.5 px-3 bg-[#4338ca] hover:bg-[#2a14b4] text-white text-xs font-semibold rounded-lg flex items-center justify-center gap-2 transition-all shadow-xs cursor-pointer"
            >
              <Sliders className="w-3.5 h-3.5" />
              <span>Review Mitigation Scenarios</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>

            <button
              onClick={handleAcknowledge}
              className={`w-full py-2 px-3 text-xs font-medium rounded-lg flex items-center justify-center gap-1.5 transition-colors cursor-pointer border ${
                riskAcknowledged
                  ? 'border-emerald-300 text-emerald-800 bg-emerald-50'
                  : 'border-[#c7c4d7] text-[#0b1c30] hover:bg-[#eff4ff]'
              }`}
            >
              <CheckCircle className="w-3.5 h-3.5 text-emerald-600" />
              <span>{riskAcknowledged ? 'Risk Acknowledged in Log' : 'Acknowledge Risk Notification'}</span>
            </button>
          </div>
        </div>
      </div>
        </>
      )}
    </div>
  );
};
