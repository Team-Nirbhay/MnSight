import React, { useEffect, useState } from 'react';
import { ScreenId } from '../types';
import { loadProductionForecast, loadShortfallRisk } from '../services/dashboardApi';
import { FALLBACK_FORECAST, FALLBACK_SHORTFALL } from '../data/contractFallback';
import { ExplorationMap } from './ExplorationMap';
import {
  Layers,
  Maximize2,
  AlertTriangle,
  Radio,
  Sliders,
  Compass,
  TrendingDown,
  ArrowRight,
} from 'lucide-react';

interface ExecutiveOverviewProps {
  onNavigate: (screen: ScreenId) => void;
  mineId?: string | null;
}

export const ExecutiveOverview: React.FC<ExecutiveOverviewProps> = ({ onNavigate, mineId }) => {
  const [showLithology, setShowLithology] = useState(true);
  const [showFaults, setShowFaults] = useState(true);
  const [showMagnetics, setShowMagnetics] = useState(false);
  const [hoveredPoint, setHoveredPoint] = useState<string | null>(null);
  const [forecastData, setForecastData] = useState(FALLBACK_FORECAST);
  const [riskData, setRiskData] = useState(FALLBACK_SHORTFALL);
  const [apiMode, setApiMode] = useState<'live' | 'demo'>('demo');

  useEffect(() => {
    if (!mineId) return;

    Promise.all([
      loadProductionForecast(mineId, 7),
      loadShortfallRisk(mineId),
    ])
      .then(([forecast, risk]) => {
        setForecastData(forecast.data);
        setRiskData(risk.data);
        setApiMode(
          forecast.mode === 'live' && risk.mode === 'live' ? 'live' : 'demo',
        );
      })
      .catch(() => {
        setApiMode('demo');
      });
  }, [mineId]);

  const forecastValue = forecastData.forecast[0]?.predicted_production;
  const targetValue = apiMode === 'live' ? riskData.target : null;
  const shortfallValue = apiMode === 'live' ? riskData.shortfall : null;
  const riskLevelLabel = riskData.risk_level ? `${riskData.risk_level} Risk` : 'Risk unavailable';
  const hasLiveOpsData = apiMode === 'live';

  return (
    <div className="space-y-4">
      {/* Key Metric Row (Compact Divided Enterprise Bar) */}
      <section
        aria-label="Key Performance Indicators"
        className="bg-white border border-[#c7c4d7] rounded-xl grid grid-cols-2 md:grid-cols-5 divide-y md:divide-y-0 md:divide-x divide-[#c7c4d7]/60 shadow-xs"
      >
        <div
          onClick={() => onNavigate('production')}
          className="p-4 flex flex-col justify-between hover:bg-[#f8f9ff] transition-colors cursor-pointer group"
        >
          <span className="text-xs text-[#565e74]">
            Current Production{!hasLiveOpsData && ' — DEMONSTRATION SAMPLE'}
          </span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-[#0b1c30]">910</span>
            <span className="text-xs text-[#565e74]">tonnes</span>
          </div>
          <div className="mt-1 text-xs text-[#464554] flex items-center justify-between">
            <span>{hasLiveOpsData ? 'Baseline actual W11' : 'Prepared sample value; not a live operational output'}</span>
            <ArrowRight className="w-3 h-3 text-[#2a14b4] opacity-0 group-hover:opacity-100 transition-opacity" />
          </div>
        </div>

        <div
          onClick={() => onNavigate('production')}
          className="p-4 flex flex-col justify-between hover:bg-[#f8f9ff] transition-colors cursor-pointer group"
        >
          <span className="text-xs text-[#565e74]">
            Forecast Production{!hasLiveOpsData && ' — DEMONSTRATION SAMPLE'}
          </span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-[#2a14b4]">
              {forecastValue !== undefined
                ? forecastValue.toLocaleString(undefined, { maximumFractionDigits: 0 })
                : '—'}
            </span>
            <span className="text-xs text-[#565e74]">tonnes/day</span>
          </div>
          <div className="mt-1 text-xs text-[#565e74] flex items-center justify-between">
            <span>{hasLiveOpsData ? 'Projected weekend run-rate' : 'Prepared sample value; not a live operational output'}</span>
            <ArrowRight className="w-3 h-3 text-[#2a14b4] opacity-0 group-hover:opacity-100 transition-opacity" />
          </div>
        </div>

        <div className="p-4 flex flex-col justify-between">
          <span className="text-xs text-[#565e74]">Production Target</span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-[#0b1c30]">
              {targetValue !== null && targetValue !== undefined
                ? targetValue.toLocaleString(undefined, { maximumFractionDigits: 0 })
                : '—'}
            </span>
            <span className="text-xs text-[#565e74]">{hasLiveOpsData ? 'tonnes' : '—'}</span>
          </div>
          <div className="mt-1 text-xs text-[#565e74]">
            {hasLiveOpsData ? 'Backend operational target' : 'Target unavailable in demo mode'}
          </div>
        </div>

        <div
          onClick={() => onNavigate('risk')}
          className="p-4 flex flex-col justify-between bg-red-50/50 hover:bg-red-50/80 transition-colors cursor-pointer group border-l border-red-100"
        >
          <div className="flex items-center justify-between">
            <span className="text-xs text-red-900 font-medium">Expected Shortfall</span>
            <span
              className={`text-xs font-mono px-1.5 py-0.5 rounded font-semibold ${
                riskData.status === 'NO_SHORTFALL'
                  ? 'bg-emerald-100 border border-emerald-200 text-emerald-700'
                  : 'bg-red-100 border border-red-200 text-red-700'
              }`}
            >
              {riskData.status === 'NO_SHORTFALL'
                ? 'NO SHORTFALL'
                : riskData.status === 'SHORTFALL'
                  ? 'SHORTFALL'
                  : '—'}
            </span>
          </div>
          <div className="mt-1 flex items-baseline gap-1">
            <span
              className={`font-mono text-xl font-bold ${
                riskData.status === 'NO_SHORTFALL' ? 'text-emerald-700' : 'text-red-700'
              }`}
            >
              {shortfallValue !== null && shortfallValue !== undefined
                ? shortfallValue.toLocaleString(undefined, { maximumFractionDigits: 0 })
                : '—'}
            </span>
            <span className="text-xs text-[#565e74]">{hasLiveOpsData ? 'tonnes' : '—'}</span>
          </div>
          <div className="mt-1 text-xs text-red-700 flex items-center justify-between">
            <span>
              {hasLiveOpsData
                ? (riskData.status === 'NO_SHORTFALL' ? 'No projected shortfall' : 'Projected production shortfall')
                : 'Shortfall unavailable in fallback mode'}
            </span>
            <TrendingDown className="w-3 h-3 text-red-700" />
          </div>
        </div>

        <div
          onClick={() => onNavigate('risk')}
          className="p-4 col-span-2 md:col-span-1 flex flex-col justify-between hover:bg-[#f8f9ff] transition-colors cursor-pointer group"
        >
          <span className="text-xs text-[#565e74]">Overall Risk Level</span>
          <div className="mt-1">
            <span
              className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-semibold ${
                riskData.risk_level === 'LOW'
                  ? 'bg-emerald-100 border border-emerald-300 text-emerald-800'
                  : riskData.risk_level === 'MEDIUM'
                    ? 'bg-amber-100 border border-amber-300 text-amber-800'
                    : 'bg-red-100 border border-red-300 text-red-800'
              }`}
            >
              <span
                className={`w-2 h-2 rounded-full ${
                  riskData.risk_level === 'LOW'
                    ? 'bg-emerald-600'
                    : riskData.risk_level === 'MEDIUM'
                      ? 'bg-amber-600'
                      : 'bg-red-600'
                }`}
              />
              {riskData.risk_level ? `${riskData.risk_level} Risk` : 'Risk unavailable'}
            </span>
          </div>
          <div className="mt-1 text-xs text-[#565e74] flex items-center justify-between">
            <span>
              {apiMode === 'live' ? 'Live backend risk assessment' : 'DEMO / FALLBACK data'}
            </span>
            <ArrowRight className="w-3 h-3 text-[#2a14b4] opacity-0 group-hover:opacity-100 transition-opacity" />
          </div>
        </div>
      </section>

      {/* Two-Column Core Section: Geological Map & Production Line Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
        {/* Left Column: Exploration Prospectivity Map Preview (6 cols) */}
        <section className="lg:col-span-6 bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs flex flex-col justify-between">
          <div className="flex items-center justify-between pb-3 border-b border-[#c7c4d7]/60">
            <div>
              <h2 className="text-base font-semibold text-[#0b1c30]">
                Exploration Prospectivity Map
              </h2>
              <p className="text-xs text-[#565e74]">PROVISIONAL GIS / DEMONSTRATION reconnaissance grid</p>
            </div>
            <div className="flex items-center gap-1.5">
              <button
                onClick={() => setShowLithology(!showLithology)}
                className={`px-2.5 py-1 border text-xs rounded flex items-center gap-1 transition-colors ${
                  showLithology
                    ? 'bg-[#eff4ff] border-[#4338ca] text-[#2a14b4] font-medium'
                    : 'bg-white border-[#c7c4d7] text-[#0b1c30]'
                }`}
              >
                <Layers className="w-3.5 h-3.5" />
                <span>Layers</span>
              </button>
              <button
                onClick={() => onNavigate('exploration')}
                className="px-2.5 py-1 bg-white border border-[#c7c4d7] text-xs text-[#0b1c30] rounded flex items-center gap-1 hover:bg-[#eff4ff] transition-colors"
                title="Open full interactive exploration workspace"
              >
                <Maximize2 className="w-3.5 h-3.5 text-[#2a14b4]" />
                <span>Expand</span>
              </button>
            </div>
          </div>

          <ExplorationMap compact onExpand={() => onNavigate('exploration')} />

          {/* Geological Map SVG Canvas */}
          <div
            onClick={() => onNavigate('exploration')}
            className="hidden relative w-full h-80 my-3 bg-[#f1f5f9] border border-[#c7c4d7]/70 rounded-lg overflow-hidden flex items-center justify-center cursor-pointer group"
          >
            {!hasLiveOpsData && (
              <div className="absolute left-3 top-3 z-10 rounded bg-amber-100 px-2 py-1 text-[10px] font-bold uppercase tracking-wide text-amber-900 border border-amber-300">
                DEMO MAP
              </div>
            )}
            <svg
              className="w-full h-full select-none"
              viewBox="0 0 600 320"
              xmlns="http://www.w3.org/2000/svg"
            >
              {/* Grid Lines Pattern */}
              <defs>
                <pattern id="grid-pattern-overview" width="40" height="40" patternUnits="userSpaceOnUse">
                  <path
                    d="M 40 0 L 0 0 0 40"
                    fill="none"
                    stroke="#cbd5e1"
                    strokeWidth="0.75"
                    strokeDasharray="2,2"
                  />
                </pattern>
              </defs>
              <rect width="100%" height="100%" fill="url(#grid-pattern-overview)" />

              {/* Lithology Contours */}
              {showLithology && (
                <>
                  <path
                    d="M 20,280 C 90,260 140,290 220,240 C 300,190 350,230 450,170 C 520,130 550,140 590,90 L 600,320 L 0,320 Z"
                    fill="#e2e8f0"
                    opacity="0.65"
                  />
                  <path
                    d="M 0,160 C 80,180 130,120 210,140 C 310,160 380,100 480,90 C 530,85 570,40 600,30 L 600,0 L 0,0 Z"
                    fill="#f8fafc"
                    opacity="0.8"
                  />
                </>
              )}

              {/* Magnetics Overlay simulation */}
              {showMagnetics && (
                <ellipse
                  cx="160"
                  cy="210"
                  rx="100"
                  ry="70"
                  fill="#6366f1"
                  opacity="0.15"
                  stroke="#4f46e5"
                  strokeDasharray="3 3"
                />
              )}

              {/* Fault Lines */}
              {showFaults && (
                <>
                  <path
                    d="M 70,300 L 260,110 L 440,70 L 580,20"
                    fill="none"
                    stroke="#64748b"
                    strokeWidth="2"
                    strokeDasharray="6,4"
                  />
                  <path
                    d="M 180,310 L 320,180 L 410,190"
                    fill="none"
                    stroke="#94a3b8"
                    strokeWidth="1.5"
                    strokeDasharray="4,4"
                  />
                </>
              )}

              {/* Area A: High Prospectivity (Southwest ridge) */}
              <polygon
                points="60,190 140,160 190,210 160,280 80,270"
                fill="#4338ca"
                fillOpacity="0.25"
                stroke="#4338ca"
                strokeWidth="2"
                className="group-hover:fill-opacity-35 transition-all"
              />
              <circle cx="125" cy="220" r="4" fill="#4338ca" />
              <text x="135" y="215" fill="#2a14b4" fontFamily="Inter" fontSize="12" fontWeight="700">
                Area A
              </text>
              <text x="135" y="230" fill="#4338ca" fontFamily="JetBrains Mono" fontSize="10">
                Index: 0.82 [High]
              </text>
              <text x="135" y="242" fill="#475569" fontFamily="Inter" fontSize="9">
                SW Shear Ridge
              </text>

              {/* Area B: Medium Prospectivity (North central vein) */}
              <polygon
                points="280,70 380,60 410,130 330,160 260,110"
                fill="#0284c7"
                fillOpacity="0.2"
                stroke="#0284c7"
                strokeWidth="1.5"
              />
              <circle cx="340" cy="110" r="3.5" fill="#0284c7" />
              <text x="350" y="105" fill="#0369a1" fontFamily="Inter" fontSize="12" fontWeight="600">
                Area B
              </text>
              <text x="350" y="120" fill="#0284c7" fontFamily="JetBrains Mono" fontSize="10">
                Index: 0.58 [Med]
              </text>
              <text x="350" y="132" fill="#475569" fontFamily="Inter" fontSize="9">
                N Central Vein
              </text>

              {/* Area C: Low Prospectivity (Eastern fault boundary) */}
              <polygon
                points="460,150 560,120 580,210 510,240 450,190"
                fill="#64748b"
                fillOpacity="0.15"
                stroke="#64748b"
                strokeWidth="1.5"
              />
              <circle cx="515" cy="180" r="3.5" fill="#64748b" />
              <text x="525" y="175" fill="#334155" fontFamily="Inter" fontSize="12" fontWeight="600">
                Area C
              </text>
              <text x="525" y="190" fill="#64748b" fontFamily="JetBrains Mono" fontSize="10">
                Index: 0.31 [Low]
              </text>
              <text x="525" y="202" fill="#475569" fontFamily="Inter" fontSize="9">
                Eastern Fault
              </text>

              {/* Borehole drill points */}
              <g fill="#b91c1c">
                <circle cx="110" cy="200" r="2.5" />
                <circle cx="150" cy="240" r="2.5" />
                <circle cx="320" cy="90" r="2.5" />
                <circle cx="360" cy="140" r="2.5" />
              </g>
            </svg>

            {/* Hover overlay cue */}
            <div className="absolute inset-0 bg-[#2a14b4]/0 group-hover:bg-[#2a14b4]/5 transition-colors flex items-center justify-center">
              <span className="opacity-0 group-hover:opacity-100 transition-opacity bg-white/90 shadow-xs px-3 py-1 rounded text-xs font-medium text-[#2a14b4] border border-[#c7c4d7]">
                Click to open Interactive Workspace & Boreholes →
              </span>
            </div>

            {/* North Compass Badge */}
            <div className="absolute top-2.5 right-2.5 bg-white/90 border border-[#c7c4d7] px-2 py-1 rounded text-center shadow-xs">
              <span className="text-[10px] font-mono font-bold block text-[#0b1c30] leading-none">
                N
              </span>
              <Compass className="w-3.5 h-3.5 text-[#2a14b4] mx-auto mt-0.5" />
            </div>

            {/* Coordinate scale stamp */}
            <div className="absolute bottom-2 left-2.5 bg-white/90 border border-[#c7c4d7] px-2 py-0.5 rounded text-[10px] font-mono text-[#565e74]">
              21°52'N, 80°12'E | GSI 1:25,000 Quad
            </div>
          </div>

          {/* Legend and Layer Toggles */}
          <div className="pt-2 flex flex-wrap items-center justify-between gap-2 border-t border-[#c7c4d7]/60 text-xs">
            <div className="flex items-center gap-3">
              <span className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded-xs bg-[#4338ca] opacity-80 inline-block"></span>
                <span className="text-[#0b1c30]">Area A (&gt;0.70 High)</span>
              </span>
              <span className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded-xs bg-[#0284c7] opacity-80 inline-block"></span>
                <span className="text-[#0b1c30]">Area B (0.50–0.70 Med)</span>
              </span>
              <span className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded-xs bg-[#64748b] opacity-80 inline-block"></span>
                <span className="text-[#0b1c30]">Area C (&lt;0.50 Low)</span>
              </span>
            </div>
            <div className="flex items-center gap-3 text-[#464554]">
              <label className="inline-flex items-center gap-1 cursor-pointer">
                <input
                  type="checkbox"
                  checked={showLithology}
                  onChange={(e) => setShowLithology(e.target.checked)}
                  className="rounded border-[#c7c4d7] text-[#2a14b4] focus:ring-0 w-3.5 h-3.5"
                />
                <span>Lithology</span>
              </label>
              <label className="inline-flex items-center gap-1 cursor-pointer">
                <input
                  type="checkbox"
                  checked={showFaults}
                  onChange={(e) => setShowFaults(e.target.checked)}
                  className="rounded border-[#c7c4d7] text-[#2a14b4] focus:ring-0 w-3.5 h-3.5"
                />
                <span>Faults</span>
              </label>
              <label className="inline-flex items-center gap-1 cursor-pointer">
                <input
                  type="checkbox"
                  checked={showMagnetics}
                  onChange={(e) => setShowMagnetics(e.target.checked)}
                  className="rounded border-[#c7c4d7] text-[#2a14b4] focus:ring-0 w-3.5 h-3.5"
                />
                <span>Magnetics</span>
              </label>
            </div>
          </div>
        </section>

        {/* Right Column: Weekly Production Run-Rate vs. 1,000t Target (6 cols) */}
        <section className="lg:col-span-6 bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs flex flex-col justify-between">
          <div className="flex items-center justify-between pb-3 border-b border-[#c7c4d7]/60">
            <div>
              <h2 className="text-base font-semibold text-[#0b1c30]">
                {hasLiveOpsData
                  ? 'Weekly Production Run-Rate vs. 1,000t Target'
                  : 'DEMO: Weekly Run-Rate vs. Sample 1,000 t Target'}
              </h2>
              <p className="text-xs text-[#565e74]">
                Weeks 1 to 14 (Q1 2026 actual & forward run-rate)
              </p>
            </div>
            <span className="bg-[#f8f9ff] border border-[#c7c4d7] text-xs font-mono px-2 py-1 rounded text-[#0b1c30] font-medium">
              Units: Metric Tonnes
            </span>
          </div>
          {!hasLiveOpsData && (
            <p className="mt-2 rounded border border-amber-300 bg-amber-50 px-2.5 py-2 text-[11px] text-amber-900">
              Prepared demonstration scenario — the 1,000 t target is not supplied by the backend.
            </p>
          )}

          {/* SVG Line Chart Canvas */}
          <div
            onClick={() => onNavigate('production')}
            className="relative w-full h-80 my-3 flex items-center justify-center cursor-pointer group"
          >
            <svg
              className="w-full h-full"
              viewBox="0 0 600 300"
              xmlns="http://www.w3.org/2000/svg"
            >
              {/* Grid Horizontals */}
              <line x1="45" y1="40" x2="570" y2="40" stroke="#e2e8f0" strokeWidth="1" />
              <text x="38" y="44" fill="#64748b" fontFamily="JetBrains Mono" fontSize="10" textAnchor="end">
                1,050
              </text>

              {/* 1,000t Strict Target Reference Line */}
              <line
                x1="45"
                y1="80"
                x2="570"
                y2="80"
                stroke="#ba1a1a"
                strokeWidth="1.5"
                strokeDasharray="4,4"
              />
              <text
                x="38"
                y="84"
                fill="#ba1a1a"
                fontFamily="JetBrains Mono"
                fontSize="10"
                fontWeight="700"
                textAnchor="end"
              >
                1,000
              </text>

              <line x1="45" y1="130" x2="570" y2="130" stroke="#e2e8f0" strokeWidth="1" />
              <text x="38" y="134" fill="#64748b" fontFamily="JetBrains Mono" fontSize="10" textAnchor="end">
                950
              </text>

              <line x1="45" y1="180" x2="570" y2="180" stroke="#e2e8f0" strokeWidth="1" />
              <text x="38" y="184" fill="#64748b" fontFamily="JetBrains Mono" fontSize="10" textAnchor="end">
                900
              </text>

              <line x1="45" y1="230" x2="570" y2="230" stroke="#e2e8f0" strokeWidth="1" />
              <text x="38" y="234" fill="#64748b" fontFamily="JetBrains Mono" fontSize="10" textAnchor="end">
                850
              </text>

              <line x1="45" y1="260" x2="570" y2="260" stroke="#cbd5e1" strokeWidth="1" />

              {/* X-Axis Labels (W01 to W14) */}
              <text x="60" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W01</text>
              <text x="97" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W02</text>
              <text x="134" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W03</text>
              <text x="171" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W04</text>
              <text x="208" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W05</text>
              <text x="245" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W06</text>
              <text x="282" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W07</text>
              <text x="319" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W08</text>
              <text x="356" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W09</text>
              <text x="393" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W10</text>
              <text x="430" y="278" fill="#2a14b4" fontFamily="JetBrains Mono" fontSize="9" fontWeight="700" textAnchor="middle">W11</text>
              <text x="467" y="278" fill="#ba1a1a" fontFamily="JetBrains Mono" fontSize="9" fontWeight="600" textAnchor="middle">W12</text>
              <text x="504" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W13</text>
              <text x="541" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W14</text>

              {/* Shaded Forecast Zone W11-W14 */}
              <rect x="430" y="40" width="140" height="220" fill="#f8fafc" opacity="0.6" stroke="#cbd5e1" strokeDasharray="3 3" />

              {/* Actual Historical Line (W01 to W11) */}
              <polyline
                fill="none"
                stroke="#4338ca"
                strokeWidth="2.5"
                points="60,190 97,160 134,200 171,140 208,170 245,130 282,150 319,100 356,160 393,140 430,170"
              />

              {/* Forecast Projection Line (W11 to W14) */}
              <polyline
                fill="none"
                stroke="#4338ca"
                strokeWidth="2.5"
                strokeDasharray="5,4"
                points="430,170 467,210 504,190 541,170"
              />

              {/* Data points */}
              <circle cx="319" cy="100" r="3.5" fill="#4338ca" />
              <circle cx="430" cy="170" r="4.5" fill="#4338ca" stroke="#ffffff" strokeWidth="1.5" />
              <circle cx="467" cy="210" r="4.5" fill="#ffffff" stroke="#ba1a1a" strokeWidth="2.5" />

              {/* W11 Active Callout */}
              <text x="430" y="156" fill="#4338ca" fontFamily="JetBrains Mono" fontSize="10" fontWeight="700" textAnchor="middle">
                910t
              </text>

              {/* W12 Forecast Deficit Callout & Gap Bracket */}
              <line x1="467" y1="80" x2="467" y2="210" stroke="#ba1a1a" strokeWidth="1.5" strokeDasharray="2,2" />
              <rect x="475" y="128" width="112" height="42" rx="4" fill="#fef2f2" stroke="#fecaca" strokeWidth="1" />
              <text x="482" y="144" fill="#991b1b" fontFamily="Inter" fontSize="10" fontWeight="700">
                Shortfall Gap
              </text>
              <text x="482" y="160" fill="#ba1a1a" fontFamily="JetBrains Mono" fontSize="10">
                -130 t (-13.0%)
              </text>
            </svg>

            {/* Hover cue */}
            <div className="absolute inset-0 bg-[#2a14b4]/0 group-hover:bg-[#2a14b4]/5 transition-colors flex items-center justify-center">
              <span className="opacity-0 group-hover:opacity-100 transition-opacity bg-white/90 shadow-xs px-3 py-1 rounded text-xs font-medium text-[#2a14b4] border border-[#c7c4d7]">
                Click to open Detailed Production Run-Rate Forecast →
              </span>
            </div>
          </div>

          {/* Chart Summary Stats Bar */}
          <div className="pt-2 grid grid-cols-3 gap-2 border-t border-[#c7c4d7]/60 text-xs">
            <div>
              <span className="text-[#565e74] block">Average Run-Rate:</span>
              <span className="font-mono text-[#0b1c30] font-semibold">905 t / week</span>
            </div>
            <div>
              <span className="text-[#565e74] block">Peak Output:</span>
              <span className="font-mono text-[#0b1c30] font-semibold">W08 (980 tonnes)</span>
            </div>
            <div>
              <span className="text-[#565e74] block">Target Compliance:</span>
              <span className="font-mono text-red-700 font-semibold">42% (3/7 weeks)</span>
            </div>
          </div>
        </section>
      </div>

      {/* Bottom Three-Column Decision Summary Section */}
      <section
        aria-label="Operational Root Cause and Recommendations"
        className="grid grid-cols-1 md:grid-cols-3 gap-4"
      >
        {/* Column 1: Shortfall Risk Breakdown */}
        <article
          onClick={() => onNavigate('risk')}
          className="bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs flex flex-col justify-between hover:border-[#2a14b4] transition-colors cursor-pointer group"
        >
          <div>
            <div className="flex items-center justify-between pb-2 border-b border-[#c7c4d7]/60">
              <h3 className="text-sm font-semibold text-[#0b1c30] flex items-center gap-1.5">
                <AlertTriangle className="w-4 h-4 text-red-600" />
                Shortfall Risk Breakdown
              </h3>
              {!hasLiveOpsData && (
                <span className="text-[10px] font-mono font-bold text-amber-900 bg-amber-100 px-1.5 py-0.5 rounded border border-amber-300">
                  DEMO
                </span>
              )}
              <span className="text-xs text-red-700 bg-red-50 px-1.5 py-0.5 rounded border border-red-200">
                {hasLiveOpsData ? 'Week 12 Projected' : 'DEMO: Week 12 Scenario'}
              </span>
            </div>
            <p className="mt-2 text-xs text-[#565e74]">
              {hasLiveOpsData
                ? 'Forecast models indicate a 130-tonne negative deviation against the statutory 1,000-tonne quota due to critical mechanical and grade constraints:'
                : 'The -130 t deficit, equipment conditions, and recovery values below are prepared sample scenario values, not operational outputs:'}
            </p>
            <ul className="mt-2 space-y-2 text-xs">
              <li className="p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/50">
                <div className="flex justify-between font-medium text-[#0b1c30]">
                  <span>Crusher #2 Overhaul</span>
                  <span className="font-mono text-red-700 font-semibold">-85 tonnes</span>
                </div>
                <p className="text-[11px] text-[#565e74] mt-0.5">
                  Mandatory planned primary jaw maintenance (18 hours downtime).
                </p>
              </li>
              <li className="p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/50">
                <div className="flex justify-between font-medium text-[#0b1c30]">
                  <span>Bench 3 Ore Dilution</span>
                  <span className="font-mono text-amber-700 font-semibold">-45 tonnes</span>
                </div>
                <p className="text-[11px] text-[#565e74] mt-0.5">
                  Localized wall faulting reduced head grade to 38.4% Mn (vs 44% baseline).
                </p>
              </li>
            </ul>
          </div>
          <div className="mt-3 pt-2 border-t border-[#c7c4d7]/60 flex items-center justify-between text-xs text-[#565e74]">
            <span>Net Weekly Deficit</span>
            <span className="font-mono text-red-700 font-bold">-130 t</span>
          </div>
        </article>

        {/* Column 2: Contributing Telemetry Factors */}
        <article
          onClick={() => onNavigate('monitoring')}
          className="bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs flex flex-col justify-between hover:border-[#2a14b4] transition-colors cursor-pointer group"
        >
          <div>
            <div className="flex items-center justify-between pb-2 border-b border-[#c7c4d7]/60">
              <h3 className="text-sm font-semibold text-[#0b1c30] flex items-center gap-1.5">
                <Radio className="w-4 h-4 text-amber-600" />
                Contributing Factors
              </h3>
              {!hasLiveOpsData && (
                <span className="text-[10px] font-mono font-bold text-amber-900 bg-amber-100 px-1.5 py-0.5 rounded border border-amber-300">
                  DEMO
                </span>
              )}
              <span className="text-xs text-[#565e74]">
                {hasLiveOpsData ? 'Telemetry stream' : 'DEMO TELEMETRY'}
              </span>
            </div>
            <p className="mt-2 text-xs text-[#565e74]">
              {hasLiveOpsData
                ? 'Active plant telemetry feeds show secondary parameter degradation elevating throughput risks:'
                : 'Equipment conditions and telemetry values below are prepared sample scenario values, not operational outputs:'}
            </p>
            <div className="mt-2 space-y-2 text-xs">
              <div className="flex items-center justify-between p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/50">
                <div>
                  <div className="font-medium text-[#0b1c30]">Feedstock Moisture Content</div>
                  <div className="text-[11px] text-[#565e74]">Surface stockpile rain absorption</div>
                </div>
                <span className="font-mono font-semibold text-amber-800 bg-amber-50 px-2 py-0.5 rounded border border-amber-200">
                  +4.2%
                </span>
              </div>
              <div className="flex items-center justify-between p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/50">
                <div>
                  <div className="font-medium text-[#0b1c30]">Conveyor C-04 Vibration</div>
                  <div className="text-[11px] text-[#565e74]">Drive pulley bearing radial spike</div>
                </div>
                <span className="font-mono font-semibold text-amber-800 bg-amber-50 px-2 py-0.5 rounded border border-amber-200">
                  Alert
                </span>
              </div>
              <div className="flex items-center justify-between p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/50">
                <div>
                  <div className="font-medium text-[#0b1c30]">Haul Truck Cycle Delay</div>
                  <div className="text-[11px] text-[#565e74]">Ramp incline slip speed limit</div>
                </div>
                <span className="font-mono font-semibold text-amber-800 bg-amber-50 px-2 py-0.5 rounded border border-amber-200">
                  +8.5 min
                </span>
              </div>
            </div>
          </div>
          <div className="mt-3 pt-2 border-t border-[#c7c4d7]/60 flex items-center justify-between text-xs text-[#565e74]">
            <span>Equipment Reliability Index</span>
            <span className="font-mono text-[#0b1c30] font-semibold">88.4%</span>
          </div>
        </article>

        {/* Column 3: Planner Recommendation & Scenario Trigger */}
        <article className="bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-2 border-b border-[#c7c4d7]/60">
              <h3 className="text-sm font-semibold text-[#0b1c30] flex items-center gap-1.5">
                <Sliders className="w-4 h-4 text-[#4338ca]" />
                Planner Recommendation
              </h3>
              {!hasLiveOpsData && (
                <span className="text-[10px] font-mono font-bold text-amber-900 bg-amber-100 px-1.5 py-0.5 rounded border border-amber-300">
                  DEMO
                </span>
              )}
              <span className="text-xs text-[#4338ca] bg-[#e5eeff] px-1.5 py-0.5 rounded font-semibold">
                {hasLiveOpsData ? 'Automated Solution' : 'DEMO RECOMMENDATION'}
              </span>
            </div>
            <p className="mt-2 text-xs text-[#565e74]">
              {hasLiveOpsData
                ? 'To mitigate the -130 tonne shortfall in Week 12, operational models recommend immediate compensatory actions:'
                : 'The -130 t shortfall and recovery values below are sample scenario values; they are not operational recommendations or outputs:'}
            </p>
            <div className="mt-2 space-y-2 text-xs">
              <div className="p-2 rounded bg-emerald-50/70 border border-emerald-200">
                <div className="flex items-center justify-between text-emerald-900 font-semibold">
                  <span>High-Grade Blend Option</span>
                  <span className="font-mono text-emerald-800">+40t recovery</span>
                </div>
                <p className="text-[11px] text-emerald-800 mt-0.5">
                  Pre-shift proportional blending with Stockpile B (48.2% Mn grade reserve).
                </p>
              </div>
              <div className="p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/50">
                <div className="flex items-center justify-between text-[#0b1c30] font-semibold">
                  <span>Haul Fleet 2 Redirection</span>
                  <span className="font-mono text-[#4338ca] font-semibold">+35t recovery</span>
                </div>
                <p className="text-[11px] text-[#565e74] mt-0.5">
                  Redirect 3 CAT-777 units from Sector 7 to Open-Pit West Cut upper bench.
                </p>
              </div>
            </div>
          </div>
          <div className="mt-3 pt-2">
            <button
              onClick={() => onNavigate('recommendations')}
              className="w-full py-2 px-3 bg-[#4338ca] hover:bg-[#2a14b4] text-white text-xs font-semibold rounded flex items-center justify-center gap-2 transition-all shadow-xs cursor-pointer"
            >
              <Sliders className="w-3.5 h-3.5" />
              <span>Open Scenario Simulator</span>
            </button>
          </div>
        </article>
      </section>
    </div>
  );
};
