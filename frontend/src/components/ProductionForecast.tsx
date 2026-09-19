import React, { useEffect, useState } from 'react';
import { WEEKLY_PRODUCTION_DATA } from '../data/mockData';
import { FALLBACK_FORECAST } from '../data/contractFallback';
import { ProductionForecastResult, ScreenId } from '../types';
import { loadProductionForecast } from '../services/dashboardApi';
import { ContentState } from './ContentState';
import { downloadFile, rowsToCsv, rowsToExcelHtml } from '../utils/fileExport';
import {
  TrendingDown,
  Download,
  AlertTriangle,
  Sliders,
  CheckCircle,
  HelpCircle,
  Clock,
  ArrowRight,
} from 'lucide-react';

interface ProductionForecastProps {
  onNavigate: (screen: ScreenId) => void;
  onShowToast: (msg: string) => void;
  mineId: string | null;
}

export const ProductionForecast: React.FC<ProductionForecastProps> = ({
  onNavigate,
  onShowToast,
  mineId,
}) => {
  const [selectedWeek, setSelectedWeek] = useState<string>('W12');
  const [horizonDays] = useState<7 | 30 | 90>(7);
  const [contractForecast, setContractForecast] = useState<ProductionForecastResult>(FALLBACK_FORECAST);
  const [contractMode, setContractMode] = useState<'live' | 'demo'>('demo');
  const [contractError, setContractError] = useState<string | null>(null);
  const hasAuthoritativeTarget = false;

  useEffect(() => {
    if (!mineId) return;
    let active = true;
    setContractError(null);
    void loadProductionForecast(mineId, horizonDays)
      .then((result) => {
        if (!active) return;
        setContractForecast(result.data);
        setContractMode(result.mode);
      })
      .catch((error: Error) => active && setContractError(error.message));
    return () => { active = false; };
  }, [mineId, horizonDays]);

  const exportHeaders = ['Date', 'Predicted production (tonnes/day)', 'Mine ID', 'Horizon days', 'Model version', 'Schema version'];
  const exportRows = contractForecast.forecast.map((point) => [
    point.date,
    point.predicted_production,
    contractForecast.mine_id,
    contractForecast.horizon_days,
    contractForecast.model_version,
    contractForecast.schema_version,
  ]);

  const handleExportCSV = () => {
    downloadFile(
      rowsToCsv(exportHeaders, exportRows),
      'M01_Validated_7_Day_Production_Forecast.csv',
      'text/csv;charset=utf-8',
    );
    onShowToast('Exported prepared demonstration forecast (CSV).');
  };

  const handleExportExcel = () => {
    downloadFile(
      rowsToExcelHtml(exportHeaders, exportRows),
      'M01_Validated_7_Day_Production_Forecast.xls',
      'application/vnd.ms-excel;charset=utf-8',
    );
    onShowToast('Exported prepared demonstration forecast (Excel).');
  };

  return (
    <div className="space-y-4">
      {/* Header bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-[#c7c4d7]/60">
        <div>
          <h1 className="text-xl font-bold text-[#0b1c30]">
            Production Run-Rate Forecast
          </h1>
          <p className="text-xs text-[#565e74]">
            Time-series run-rate modeling, capacity deficit projections, and shortfall early screening
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleExportCSV}
            type="button"
            aria-label="Export production data as CSV"
            className="px-2.5 py-1 bg-white border border-[#c7c4d7] hover:bg-[#eff4ff] text-xs font-medium rounded flex items-center gap-1.5 transition-colors text-[#0b1c30] cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-[#565e74]" />
            <span>Export CSV</span>
          </button>
          <button
            onClick={handleExportExcel}
            type="button"
            aria-label="Export production data for Excel"
            className="px-2.5 py-1 bg-white border border-[#c7c4d7] hover:bg-[#eff4ff] text-xs font-medium rounded flex items-center gap-1.5 transition-colors text-[#0b1c30] cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-[#565e74]" />
            <span>Export Excel</span>
          </button>
          <button
            type="button"
            disabled
            title="Awaiting authoritative target and recommendation contract"
            className="px-3 py-1 bg-slate-200 text-slate-500 text-xs font-semibold rounded flex items-center gap-1.5 cursor-not-allowed"
          >
            <Sliders className="w-3.5 h-3.5" />
            <span>Simulate Scenarios</span>
          </button>
        </div>
      </div>

      <section className="bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs space-y-3" aria-label="MVP forecast API contract">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-sm font-semibold text-[#0b1c30]">Contract Forecast - {mineId ?? 'Mine not registered'}</h2>
            <p className="text-xs text-[#565e74]">Exact mnsight_io response shape | tonnes/day | schema {contractForecast.schema_version}</p>
          </div>
          <div className="flex items-center gap-2" aria-label="Forecast horizon">
            {([7, 30, 90] as const).map((days) => (
              <button key={days} type="button" disabled={days !== 7} aria-pressed={days === horizonDays} title={days === 7 ? 'MVP forecast horizon' : 'Awaiting backend output'} className={`rounded px-2.5 py-1 text-xs font-semibold ${days === 7 ? 'bg-[#4338ca] text-white' : 'bg-slate-100 text-slate-400 cursor-not-allowed'}`}>{days} days</button>
            ))}
            <span className={`rounded px-2 py-1 text-[10px] font-bold ${contractMode === 'live' ? 'bg-emerald-100 text-emerald-900' : 'bg-amber-100 text-amber-900'}`}>{contractMode === 'live' ? 'LIVE API' : 'DEMO FALLBACK'}</span>
          </div>
        </div>
        {contractMode !== 'live' && (
          <div className="rounded border border-amber-300 bg-amber-50 px-3 py-2 text-[11px] text-amber-900">
            Demo mode is active: this forecast is contract-compatible sample data and is not authoritative for operational decisions.
          </div>
        )}
        {!mineId ? (
          <ContentState type="empty" title="Mine ID not registered" message="Only pilot mine M01 is confirmed. Select Balaghat Block-7 or wait for the backend mine registry." />
        ) : contractError ? (
          <ContentState type="error" message={contractError} />
        ) : contractForecast.forecast.length === 0 ? (
          <ContentState type="empty" title="No forecast available" message="The API returned a valid empty forecast. No chart points were fabricated." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead><tr className="border-b border-[#c7c4d7] text-left text-[#565e74]"><th className="p-2">Date</th><th className="p-2">Predicted production</th></tr></thead>
              <tbody>{contractForecast.forecast.map((point) => <tr key={point.date} className="border-b border-[#c7c4d7]/40"><td className="p-2 font-mono">{point.date}</td><td className="p-2 font-mono font-semibold">{point.predicted_production.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} tonnes/day</td></tr>)}</tbody>
            </table>
            <p className="mt-2 text-[11px] text-[#565e74]">Model: {contractForecast.model_version} | Horizon: {contractForecast.horizon_days} days</p>
          </div>
        )}
      </section>

      {!hasAuthoritativeTarget && (
        <ContentState
          type="empty"
          title="Target and shortfall unavailable"
          message="Prepared demonstration forecast available, but no authoritative horizon-specific target was returned by the API. MnSight will not calculate a target from the annual benchmark or display an invented shortfall."
        />
      )}

      {hasAuthoritativeTarget && (
        <>

      {/* Top 5 Metric Cards */}
      <section
        aria-label="Production Key Figures"
        className="bg-white border border-[#c7c4d7] rounded-xl grid grid-cols-2 md:grid-cols-5 divide-y md:divide-y-0 md:divide-x divide-[#c7c4d7]/60 shadow-xs"
      >
        <div className="p-4 flex flex-col justify-between">
          <span className="text-xs text-[#565e74]">Current Production</span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-[#0b1c30]">910</span>
            <span className="text-xs text-[#565e74]">tonnes</span>
          </div>
          <div className="mt-1 text-xs text-[#565e74]">Week 11 Actual (-2.1% WoW)</div>
        </div>

        <div className="p-4 flex flex-col justify-between bg-indigo-50/30">
          <span className="text-xs text-[#4338ca] font-medium">Forecast Production</span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-[#2a14b4]">870</span>
            <span className="text-xs text-[#4338ca]">tonnes</span>
          </div>
          <div className="mt-1 text-xs text-[#565e74]">Week 12 Projected Run-rate</div>
        </div>

        <div className="p-4 flex flex-col justify-between">
          <span className="text-xs text-[#565e74]">Production Target</span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-[#0b1c30]">1,000</span>
            <span className="text-xs text-[#565e74]">tonnes</span>
          </div>
          <div className="mt-1 text-xs text-[#565e74]">Statutory Weekly Quota</div>
        </div>

        <div
          onClick={() => onNavigate('risk')}
          className="p-4 flex flex-col justify-between bg-red-50/60 hover:bg-red-50/90 transition-colors cursor-pointer group"
        >
          <div className="flex items-center justify-between">
            <span className="text-xs text-red-900 font-medium">Expected Deficit</span>
            <span className="bg-red-100 text-red-700 text-xs font-mono font-bold px-1.5 py-0.5 rounded border border-red-200">
              -13.0%
            </span>
          </div>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-red-700">-130</span>
            <span className="text-xs text-red-800">tonnes</span>
          </div>
          <div className="mt-1 text-xs text-red-700 flex items-center justify-between">
            <span>Critical Shortfall (W12)</span>
            <TrendingDown className="w-3.5 h-3.5 text-red-700" />
          </div>
        </div>

        <div className="p-4 col-span-2 md:col-span-1 flex flex-col justify-between">
          <div className="flex items-center justify-between">
            <span className="text-xs text-[#565e74]">MTD Delivery</span>
            <span className="text-xs font-mono font-semibold text-[#0b1c30]">93.5%</span>
          </div>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono text-xl font-bold text-[#0b1c30]">3,740</span>
            <span className="text-xs text-[#565e74]">/ 4,000 t</span>
          </div>
          <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden mt-1">
            <div className="bg-[#4338ca] h-full rounded-full" style={{ width: '93.5%' }}></div>
          </div>
        </div>
      </section>

      {/* Production Trajectory: Run-Rate vs Model Graph */}
      <section className="bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs">
        <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[#c7c4d7]/60">
          <div>
            <h2 className="text-base font-semibold text-[#0b1c30]">
              Production Trajectory: Actual Run-Rate vs. Forecast Model (Weeks 1 to 14)
            </h2>
            <p className="text-xs text-[#565e74]">
              Illustrative uncertainty band for W12–W14; non-authoritative intervals are shown until the project API is available
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-4 text-xs">
            <div className="flex items-center gap-1.5">
              <span className="w-3.5 h-0.5 bg-[#4338ca] inline-block"></span>
              <span className="text-[#0b1c30] font-medium">Historical Actuals</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="w-3.5 h-0.5 border-t-2 border-dashed border-[#4338ca] inline-block"></span>
              <span className="text-[#4338ca] font-semibold">Forecast Run-Rate</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span className="w-3.5 h-0.5 border-t-2 border-dashed border-red-600 inline-block"></span>
              <span className="text-red-700 font-semibold">1,000t Strict Quota</span>
            </div>
          </div>
        </div>

        {/* Large Interactive SVG Chart */}
        <div className="relative w-full h-84 my-4 flex items-center justify-center">
          <svg
            className="w-full h-full"
            viewBox="0 0 750 320"
            xmlns="http://www.w3.org/2000/svg"
          >
            <defs>
              <linearGradient id="forecastHatch" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="#fee2e2" stopOpacity="0.4" />
                <stop offset="100%" stopColor="#fef2f2" stopOpacity="0.8" />
              </linearGradient>
            </defs>

            {/* Background Grid */}
            <line x1="55" y1="30" x2="710" y2="30" stroke="#f1f5f9" strokeWidth="1" />
            <text x="48" y="34" fill="#94a3b8" fontFamily="JetBrains Mono" fontSize="10" textAnchor="end">
              1,050 t
            </text>

            {/* Target Line (1,000 Tonnes Red Dashed) */}
            <line
              x1="55"
              y1="75"
              x2="710"
              y2="75"
              stroke="#ba1a1a"
              strokeWidth="1.8"
              strokeDasharray="6,4"
            />
            <text
              x="48"
              y="79"
              fill="#ba1a1a"
              fontFamily="JetBrains Mono"
              fontSize="10"
              fontWeight="800"
              textAnchor="end"
            >
              1,000 t
            </text>

            <line x1="55" y1="125" x2="710" y2="125" stroke="#f1f5f9" strokeWidth="1" />
            <text x="48" y="129" fill="#94a3b8" fontFamily="JetBrains Mono" fontSize="10" textAnchor="end">
              950 t
            </text>

            <line x1="55" y1="175" x2="710" y2="175" stroke="#f1f5f9" strokeWidth="1" />
            <text x="48" y="179" fill="#94a3b8" fontFamily="JetBrains Mono" fontSize="10" textAnchor="end">
              900 t
            </text>

            <line x1="55" y1="225" x2="710" y2="225" stroke="#f1f5f9" strokeWidth="1" />
            <text x="48" y="229" fill="#94a3b8" fontFamily="JetBrains Mono" fontSize="10" textAnchor="end">
              850 t
            </text>

            <line x1="55" y1="260" x2="710" y2="260" stroke="#cbd5e1" strokeWidth="1" />

            {/* Forecast Zone Shading */}
            <rect x="525" y="30" width="185" height="230" fill="url(#forecastHatch)" />
            <text x="617" y="50" fill="#991b1b" fontFamily="Inter" fontSize="10" fontWeight="700" textAnchor="middle">
              PREDICTIVE FORECAST HORIZON
            </text>

            {/* Deficit Bracket Zone at W12 */}
            <line x1="575" y1="75" x2="575" y2="205" stroke="#ba1a1a" strokeWidth="1.5" strokeDasharray="3 3" />
            <polygon points="571,85 575,75 579,85" fill="#ba1a1a" />
            <polygon points="571,195 575,205 579,195" fill="#ba1a1a" />

            {/* Deficit callout label */}
            <rect x="585" y="120" width="115" height="42" rx="4" fill="#ffffff" stroke="#fca5a5" strokeWidth="1" />
            <text x="593" y="136" fill="#991b1b" fontFamily="Inter" fontSize="10" fontWeight="700">
              Week 12 Shortfall
            </text>
            <text x="593" y="152" fill="#ba1a1a" fontFamily="JetBrains Mono" fontSize="11" fontWeight="700">
              -130 t (-13.0%)
            </text>

            {/* Confidence Interval Fan */}
            <polygon
              points="525,165 575,185 635,165 685,140 685,180 635,210 575,225 525,165"
              fill="#c7d2fe"
              opacity="0.35"
            />

            {/* Historical Line (W01 to W11) */}
            {/* W01: 940 (135) | W02: 960 (115) | W03: 920 (155) | W04: 980 (95) | W05: 970 (105) | W06: 955 (120) | W07: 940 (135) | W08: 965 (110) | W09: 950 (125) | W10: 930 (145) | W11: 910 (165) */}
            <polyline
              fill="none"
              stroke="#4338ca"
              strokeWidth="3"
              points="75,135 120,115 165,155 210,95 255,105 300,120 345,135 390,110 435,125 480,145 525,165"
            />

            {/* Forecast Line (W11 to W14) */}
            {/* W11: 910 (165) -> W12: 870 (205) -> W13: 890 (185) -> W14: 915 (160) */}
            <polyline
              fill="none"
              stroke="#4338ca"
              strokeWidth="2.5"
              strokeDasharray="6,4"
              points="525,165 575,205 635,185 685,160"
            />

            {/* Data points */}
            <circle cx="75" cy="135" r="3.5" fill="#4338ca" />
            <circle cx="120" cy="115" r="3.5" fill="#4338ca" />
            <circle cx="165" cy="155" r="3.5" fill="#4338ca" />
            <circle cx="210" cy="95" r="3.5" fill="#4338ca" />
            <circle cx="255" cy="105" r="3.5" fill="#4338ca" />
            <circle cx="300" cy="120" r="3.5" fill="#4338ca" />
            <circle cx="345" cy="135" r="3.5" fill="#4338ca" />
            <circle cx="390" cy="110" r="3.5" fill="#4338ca" />
            <circle cx="435" cy="125" r="3.5" fill="#4338ca" />
            <circle cx="480" cy="145" r="3.5" fill="#4338ca" />

            {/* W11 Active Pin */}
            <circle cx="525" cy="165" r="5" fill="#2a14b4" stroke="#ffffff" strokeWidth="2" />
            <rect x="502" y="138" width="46" height="20" rx="3" fill="#2a14b4" />
            <text x="525" y="152" fill="#ffffff" fontFamily="JetBrains Mono" fontSize="10" fontWeight="700" textAnchor="middle">
              910t
            </text>

            {/* W12 Forecast Pin */}
            <circle cx="575" cy="205" r="5.5" fill="#ffffff" stroke="#ba1a1a" strokeWidth="2.5" />
            <text x="575" y="222" fill="#ba1a1a" fontFamily="JetBrains Mono" fontSize="10" fontWeight="700" textAnchor="middle">
              870t
            </text>

            {/* W13 & W14 Forecast Points */}
            <circle cx="635" cy="185" r="4" fill="#ffffff" stroke="#4338ca" strokeWidth="2" />
            <circle cx="685" cy="160" r="4" fill="#ffffff" stroke="#4338ca" strokeWidth="2" />

            {/* X-Axis Tick Labels */}
            <text x="75" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W01</text>
            <text x="120" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W02</text>
            <text x="165" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W03</text>
            <text x="210" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W04</text>
            <text x="255" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W05</text>
            <text x="300" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W06</text>
            <text x="345" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W07</text>
            <text x="390" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W08</text>
            <text x="435" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W09</text>
            <text x="480" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W10</text>
            <text x="525" y="278" fill="#2a14b4" fontFamily="JetBrains Mono" fontSize="10" fontWeight="800" textAnchor="middle">W11 (Cur)</text>
            <text x="575" y="278" fill="#ba1a1a" fontFamily="JetBrains Mono" fontSize="10" fontWeight="800" textAnchor="middle">W12 (Dip)</text>
            <text x="635" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W13</text>
            <text x="685" y="278" fill="#64748b" fontFamily="JetBrains Mono" fontSize="9" textAnchor="middle">W14</text>
          </svg>
        </div>
      </section>

      {/* Lower Split: Telemetry Table + Forecast Interpretation */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Left Column: Weekly Schedule Table (7 cols) */}
        <section className="lg:col-span-7 bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs">
          <div className="flex items-center justify-between pb-3 border-b border-[#c7c4d7]/60">
            <div>
              <h3 className="text-sm font-semibold text-[#0b1c30]">
                Weekly Production Telemetry & Schedule
              </h3>
              <p className="text-xs text-[#565e74]">
                Target comparisons, run-rate variance, and status tags
              </p>
            </div>
            <span className="text-xs font-mono text-[#565e74]">Q1 2026</span>
          </div>

          <div className="mt-3 overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="border-b border-[#c7c4d7] bg-[#f8f9ff] text-[#565e74]">
                  <th className="py-2 px-2 font-semibold">Week</th>
                  <th className="py-2 px-2 font-semibold">Actual</th>
                  <th className="py-2 px-2 font-semibold">Forecast</th>
                  <th className="py-2 px-2 font-semibold">Target</th>
                  <th className="py-2 px-2 font-semibold">Variance</th>
                  <th className="py-2 px-2 font-semibold">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#c7c4d7]/50 font-mono">
                {WEEKLY_PRODUCTION_DATA.slice(8).map((row) => {
                  const isW12 = row.week === 'W12';
                  return (
                    <tr
                      key={row.week}
                      onClick={() => setSelectedWeek(row.week)}
                      className={`hover:bg-[#eff4ff] cursor-pointer transition-colors ${
                        isW12 ? 'bg-red-50/40 font-semibold' : ''
                      }`}
                    >
                      <td className="py-2.5 px-2 font-bold text-[#0b1c30]">
                        {row.week} {row.isCurrent && '★'}
                      </td>
                      <td className="py-2.5 px-2 text-[#0b1c30]">
                        {row.actual ? `${row.actual} t` : '—'}
                      </td>
                      <td className="py-2.5 px-2 text-[#2a14b4]">
                        {row.forecast ? `${row.forecast} t` : '—'}
                      </td>
                      <td className="py-2.5 px-2 text-[#565e74]">{row.target} t</td>
                      <td className={`py-2.5 px-2 ${row.variance < -100 ? 'text-red-700 font-bold' : 'text-amber-700'}`}>
                        {row.variance > 0 ? `+${row.variance}` : row.variance} t
                      </td>
                      <td className="py-2.5 px-2 font-sans">
                        <span
                          className={`text-[10px] font-semibold px-2 py-0.5 rounded ${
                            row.status === 'Shortfall'
                              ? 'bg-red-100 text-red-800 border border-red-200'
                              : row.status === 'Attention'
                              ? 'bg-amber-100 text-amber-900'
                              : 'bg-emerald-100 text-emerald-800'
                          }`}
                        >
                          {row.status}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </section>

        {/* Right Column: Model Diagnostics & Attribution (5 cols) */}
        <section className="lg:col-span-5 bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center justify-between pb-3 border-b border-[#c7c4d7]/60">
              <h3 className="text-sm font-semibold text-[#0b1c30] flex items-center gap-1.5">
                <AlertTriangle className="w-4 h-4 text-red-600" />
                Forecast Interpretation ({selectedWeek})
              </h3>
              <span className="text-xs font-mono text-red-700 bg-red-50 px-2 py-0.5 rounded border border-red-200 font-bold">
                -130t Gap
              </span>
            </div>

            <div className="mt-3 space-y-2.5 text-xs text-[#464554]">
              <p>
                Deterministic run-rate simulation projects Week 12 throughput will dip to{' '}
                <strong className="text-[#0b1c30]">870 tonnes</strong> against the 1,000-tonne statutory quota:
              </p>

              <div className="p-2.5 rounded-lg bg-[#f8f9ff] border border-[#c7c4d7]/60 space-y-1.5">
                <div className="flex items-center justify-between text-[#0b1c30] font-semibold">
                  <span>Primary Jaw Crusher Overhaul</span>
                  <span className="font-mono text-red-700">-85 t</span>
                </div>
                <p className="text-[11px] text-[#565e74]">
                  Scheduled 18-hour liner replacement on Metso C160 primary jaw crusher reduces available plant crushing hours.
                </p>
              </div>

              <div className="p-2.5 rounded-lg bg-[#f8f9ff] border border-[#c7c4d7]/60 space-y-1.5">
                <div className="flex items-center justify-between text-[#0b1c30] font-semibold">
                  <span>Pit Bench 4 Ore Dilution</span>
                  <span className="font-mono text-amber-700">-45 t</span>
                </div>
                <p className="text-[11px] text-[#565e74]">
                  Temporary transition into fractured hanging wall schist reduces run-of-mine feed grade to 38.4% Mn.
                </p>
              </div>
            </div>

            {/* Factor Weight Attribution (SHAP bars) */}
            <div className="mt-4 pt-3 border-t border-[#c7c4d7]/60 space-y-2">
              <span className="text-xs font-semibold text-[#0b1c30] block">
                Model Driver Attribution (Feature Weights)
              </span>

              <div className="space-y-1.5 text-xs">
                <div>
                  <div className="flex justify-between text-[11px] text-[#565e74]">
                    <span>Crusher Mechanical Availability</span>
                    <span className="font-mono font-bold text-[#0b1c30]">45%</span>
                  </div>
                  <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                    <div className="bg-red-600 h-full rounded-full" style={{ width: '45%' }}></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-[11px] text-[#565e74]">
                    <span>Grade Dilution & In-situ Variability</span>
                    <span className="font-mono font-bold text-[#0b1c30]">25%</span>
                  </div>
                  <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                    <div className="bg-amber-500 h-full rounded-full" style={{ width: '25%' }}></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-[11px] text-[#565e74]">
                    <span>Haulage Road Drainage & Traction</span>
                    <span className="font-mono font-bold text-[#0b1c30]">15%</span>
                  </div>
                  <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                    <div className="bg-[#4338ca] h-full rounded-full" style={{ width: '15%' }}></div>
                  </div>
                </div>

                <div>
                  <div className="flex justify-between text-[11px] text-[#565e74]">
                    <span>Blasting Fragmentation Size Distribution</span>
                    <span className="font-mono font-bold text-[#0b1c30]">15%</span>
                  </div>
                  <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                    <div className="bg-slate-500 h-full rounded-full" style={{ width: '15%' }}></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="pt-2 border-t border-[#c7c4d7]/60">
            <button
              onClick={() => onNavigate('recommendations')}
              className="w-full py-2 px-3 bg-[#4338ca] hover:bg-[#2a14b4] text-white text-xs font-semibold rounded flex items-center justify-center gap-2 transition-all shadow-xs cursor-pointer"
            >
              <Sliders className="w-3.5 h-3.5" />
              <span>Simulate Mitigation Scenarios for W12</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </section>
      </div>
        </>
      )}
    </div>
  );
};
