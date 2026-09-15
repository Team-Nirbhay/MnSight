import React, { useEffect, useState } from 'react';
import { SCENARIO_DATA } from '../data/mockData';
import { ScreenId, ScenarioOption, mapEngineResponseToScenarios } from '../types';
import { loadRecommendations } from '../services/dashboardApi';
import {
  Sliders,
  CheckCircle,
  TrendingUp,
  AlertTriangle,
  ArrowRight,
  Send,
  FileCheck,
  ShieldCheck,
  Layers,
} from 'lucide-react';

interface RecommendationsViewProps {
  onNavigate: (screen: ScreenId) => void;
  onShowToast: (msg: string) => void;
  mineId?: string | null;
}

export const RecommendationsView: React.FC<RecommendationsViewProps> = ({
  onNavigate,
  onShowToast,
  mineId,
}) => {
  const [activeScenarioId, setActiveScenarioId] = useState<'baseline' | 'scenarioA' | 'scenarioB'>('scenarioA');
  const [isDispatched, setIsDispatched] = useState<boolean>(false);
  const [scenarios, setScenarios] = useState<Record<string, ScenarioOption>>(SCENARIO_DATA);
  const [dataMode, setDataMode] = useState<'live' | 'demo'>('demo');

  useEffect(() => {
    if (!mineId) return;
    let active = true;
    void loadRecommendations(mineId)
      .then((result) => {
        if (!active) return;
        if (result.mode === 'live') {
          setScenarios(mapEngineResponseToScenarios(result.data));
        } else {
          // Demo fallback: use the existing SCENARIO_DATA
          setScenarios(SCENARIO_DATA);
        }
        setDataMode(result.mode);
      })
      .catch(() => {
        if (!active) return;
        setScenarios(SCENARIO_DATA);
        setDataMode('demo');
      });
    return () => { active = false; };
  }, [mineId]);

  const currentScenario = scenarios[activeScenarioId] || SCENARIO_DATA[activeScenarioId] || SCENARIO_DATA.scenarioA;

  const handleDispatchPlan = () => {
    setIsDispatched(true);
    onShowToast(`"${currentScenario.name}" recorded for planner review (demonstration only).`);
  };

  return (
    <div className="space-y-4">
      {/* Header bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-[#c7c4d7]/60">
        <div>
          <h1 className="text-xl font-bold text-[#0b1c30]">
            Operational Scenario Evaluation & Simulation
          </h1>
          <p className="text-xs text-[#565e74]">
            Trade-off modeling, compensatory blend ratios, and shift schedule optimization for Week 12
          </p>
        </div>
        <div className="flex items-center gap-2">
          {dataMode === 'live' && (
            <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-emerald-100 text-emerald-800 border border-emerald-300 font-semibold">
              Live Engine API
            </span>
          )}
          {dataMode === 'demo' && (
            <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-amber-100 text-amber-800 border border-amber-300 font-medium">
              Demo Scenarios
            </span>
          )}
          <button
            onClick={() => onNavigate('risk')}
            className="px-2.5 py-1 bg-white border border-[#c7c4d7] hover:bg-[#eff4ff] text-xs font-medium rounded flex items-center gap-1.5 transition-colors text-[#0b1c30] cursor-pointer"
          >
            <AlertTriangle className="w-3.5 h-3.5 text-red-600" />
            <span>Back to Risk Screening</span>
          </button>
        </div>
      </div>

      {/* Scenario Selection Tabs */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {/* Baseline Card */}
        <button
          type="button"
          aria-pressed={activeScenarioId === 'baseline'}
          onClick={() => setActiveScenarioId('baseline')}
          className={`p-4 rounded-xl border text-left cursor-pointer transition-all ${
            activeScenarioId === 'baseline'
              ? 'bg-[#eff4ff] border-[#2a14b4] ring-2 ring-[#2a14b4]/20 shadow-xs'
              : 'bg-white border-[#c7c4d7] hover:bg-[#f8f9ff]'
          }`}
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-[#565e74]">{scenarios.baseline?.tag || 'Status Quo'}</span>
            <span className="text-[10px] font-mono bg-slate-100 text-slate-700 px-1.5 py-0.5 rounded font-medium">
              Baseline
            </span>
          </div>
          <h2 className="text-base font-bold text-[#0b1c30] mt-1">
            {scenarios.baseline?.name || 'Current Plan (Unmitigated)'}
          </h2>
          <div className="mt-3 flex items-baseline justify-between">
            <div>
              <span className="text-xs text-[#565e74] block">Forecast</span>
              <span className="font-mono text-xl font-bold text-[#0b1c30]">{scenarios.baseline?.forecast ?? 870} t</span>
            </div>
            <div className="text-right">
              <span className="text-xs text-red-700 font-medium block">Shortfall</span>
              <span className="font-mono text-base font-bold text-red-700">{scenarios.baseline?.remainingGap ?? -130} t</span>
            </div>
          </div>
        </button>

        {/* Scenario A Card */}
        <button
          type="button"
          aria-pressed={activeScenarioId === 'scenarioA'}
          onClick={() => setActiveScenarioId('scenarioA')}
          className={`p-4 rounded-xl border text-left cursor-pointer transition-all relative ${
            activeScenarioId === 'scenarioA'
              ? 'bg-emerald-50/50 border-[#005137] ring-2 ring-emerald-600/20 shadow-xs'
              : 'bg-white border-[#c7c4d7] hover:bg-[#f8f9ff]'
          }`}
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-emerald-800">{scenarios.scenarioA?.tag || 'Recommended Plan'}</span>
            <span className="text-[10px] font-mono bg-emerald-100 text-emerald-900 px-1.5 py-0.5 rounded font-bold border border-emerald-300">
              ★ Highest Feasibility
            </span>
          </div>
          <h2 className="text-base font-bold text-[#0b1c30] mt-1">
            {scenarios.scenarioA?.name || 'Scenario A: High-Grade Blend'}
          </h2>
          <div className="mt-3 flex items-baseline justify-between">
            <div>
              <span className="text-xs text-[#565e74] block">Forecast</span>
              <span className="font-mono text-xl font-bold text-[#2a14b4]">{scenarios.scenarioA?.forecast ?? 910} t</span>
            </div>
            <div className="text-right">
              <span className="text-xs text-emerald-800 font-semibold block">Recovered</span>
              <span className="font-mono text-base font-bold text-emerald-800">+{scenarios.scenarioA?.deltaFromBaseline ?? 40} t</span>
            </div>
          </div>
        </button>

        {/* Scenario B Card */}
        <button
          type="button"
          aria-pressed={activeScenarioId === 'scenarioB'}
          onClick={() => setActiveScenarioId('scenarioB')}
          className={`p-4 rounded-xl border text-left cursor-pointer transition-all ${
            activeScenarioId === 'scenarioB'
              ? 'bg-indigo-50/50 border-[#4338ca] ring-2 ring-indigo-500/20 shadow-xs'
              : 'bg-white border-[#c7c4d7] hover:bg-[#f8f9ff]'
          }`}
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-[#4338ca]">{scenarios.scenarioB?.tag || 'Aggressive Plan'}</span>
            <span className="text-[10px] font-mono bg-indigo-100 text-[#4338ca] px-1.5 py-0.5 rounded font-semibold">
              Maximum Yield
            </span>
          </div>
          <h2 className="text-base font-bold text-[#0b1c30] mt-1">
            {scenarios.scenarioB?.name || 'Scenario B: Haulage Surge'}
          </h2>
          <div className="mt-3 flex items-baseline justify-between">
            <div>
              <span className="text-xs text-[#565e74] block">Forecast</span>
              <span className="font-mono text-xl font-bold text-[#4338ca]">{scenarios.scenarioB?.forecast ?? 940} t</span>
            </div>
            <div className="text-right">
              <span className="text-xs text-emerald-800 font-semibold block">Recovered</span>
              <span className="font-mono text-base font-bold text-emerald-800">+{scenarios.scenarioB?.deltaFromBaseline ?? 70} t</span>
            </div>
          </div>
        </button>
      </div>

      {/* Main Comparison Section */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
        {/* Left Column: Action Levers & Breakdown (7 cols) */}
        <div className="lg:col-span-7 bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs space-y-4">
          <div className="pb-3 border-b border-[#c7c4d7]/60 flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-[#0b1c30]">
                {currentScenario.name}
              </h3>
              <p className="text-xs text-[#565e74]">{currentScenario.description}</p>
            </div>
            <span className="text-xs font-mono font-bold px-2 py-0.5 rounded bg-[#dae2fd] text-[#565e74]">
              {currentScenario.tag}
            </span>
          </div>

          {/* Actionable Levers List */}
          <div>
            <h4 className="text-xs font-semibold text-[#0b1c30] mb-2 flex items-center justify-between">
              <span>Operational Action Levers</span>
              <span className="text-[#565e74] font-normal">Execution Package</span>
            </h4>

            {currentScenario.levers.length === 0 ? (
              <div className="p-4 rounded-lg bg-[#f8f9ff] border border-[#c7c4d7] text-center text-xs text-[#565e74]">
                No operational mitigation levers applied in status quo baseline. Projected deficit remains at -130 tonnes.
              </div>
            ) : (
              <div className="space-y-2.5">
                {currentScenario.levers.map((lever, idx) => (
                  <div
                    key={idx}
                    className="p-3 rounded-lg bg-[#f8f9ff] border border-[#c7c4d7]/70 space-y-1"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-xs text-[#0b1c30]">
                        {lever.title}
                      </span>
                      <span className="font-mono text-xs font-bold text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                        {lever.gain}
                      </span>
                    </div>
                    <p className="text-xs text-[#464554] leading-relaxed">
                      {lever.description}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Waterfall recovery visualization */}
          <div className="pt-2 border-t border-[#c7c4d7]/60 space-y-2">
            <span className="text-xs font-semibold text-[#0b1c30] block">
              Yield Recovery Waterfall (Week 12 Run-Rate)
            </span>

            <div className="space-y-1.5 text-xs font-mono">
              <div className="flex justify-between items-center text-[#565e74]">
                <span>1. Baseline Projected Output</span>
                <span className="font-bold text-[#0b1c30]">870 tonnes</span>
              </div>
              {currentScenario.deltaFromBaseline > 0 && (
                <div className="flex justify-between items-center text-emerald-800 font-semibold">
                  <span>2. Mitigation Levers Net Recovery</span>
                  <span>+{currentScenario.deltaFromBaseline} tonnes</span>
                </div>
              )}
              <div className="flex justify-between items-center text-[#2a14b4] font-bold border-t border-[#c7c4d7]/60 pt-1">
                <span>3. Revised Forecast Output</span>
                <span>{currentScenario.forecast} tonnes</span>
              </div>
              <div className="flex justify-between items-center text-red-700 font-semibold">
                <span>Remaining Deficit to 1,000t Quota</span>
                <span>{currentScenario.remainingGap} tonnes</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Scenario Viability & Execution Dispatch (5 cols) */}
        <div className="lg:col-span-5 bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs flex flex-col justify-between space-y-4">
          <div>
            <h3 className="text-sm font-semibold text-[#0b1c30] pb-2 border-b border-[#c7c4d7]/60 flex items-center justify-between">
              <span>Operational Viability Matrix</span>
              <ShieldCheck className="w-4 h-4 text-[#4338ca]" />
            </h3>

            <div className="mt-3 space-y-3 text-xs">
              <div className="flex justify-between items-center p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
                <span className="text-[#565e74]">Feasibility Rating:</span>
                <span
                  className={`font-semibold px-2 py-0.5 rounded ${
                    currentScenario.feasibility === 'High'
                      ? 'bg-emerald-100 text-emerald-900'
                      : 'bg-amber-100 text-amber-900'
                  }`}
                >
                  {currentScenario.feasibility} Feasibility
                </span>
              </div>

              <div className="flex justify-between items-center p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
                <span className="text-[#565e74]">Cost Impact:</span>
                <span className="font-semibold text-[#0b1c30]">
                  {currentScenario.costImpact} Marginal Expense
                </span>
              </div>

              <div className="flex justify-between items-center p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
                <span className="text-[#565e74]">Crew & Shift Disruption:</span>
                <span className="font-semibold text-[#0b1c30]">
                  {currentScenario.operationalShift} Disruption
                </span>
              </div>

              <div className="p-3 rounded-lg bg-indigo-50/50 border border-indigo-200 text-xs text-indigo-950 leading-relaxed">
                <span className="font-bold block mb-1">Mine Planner Recommendation:</span>
                Scenario A provides the safest risk-adjusted return by utilizing high-grade reserves already on surface without requiring long-distance hauler redeployment.
              </div>
            </div>
          </div>

          <div className="pt-3 border-t border-[#c7c4d7]/60 space-y-2">
            <button
              onClick={handleDispatchPlan}
              disabled={activeScenarioId === 'baseline' || isDispatched}
              className={`w-full py-2.5 px-3 text-xs font-semibold rounded-lg flex items-center justify-center gap-2 transition-all shadow-xs cursor-pointer ${
                isDispatched
                  ? 'bg-emerald-100 text-emerald-900 border border-emerald-300 cursor-default'
                  : activeScenarioId === 'baseline'
                  ? 'bg-slate-200 text-slate-500 cursor-not-allowed'
                  : 'bg-[#4338ca] hover:bg-[#2a14b4] text-white'
              }`}
            >
              {isDispatched ? (
                <>
                  <CheckCircle className="w-4 h-4 text-emerald-700" />
                  <span>Recorded for Planner Review (Demo)</span>
                </>
              ) : (
                <>
                  <Send className="w-3.5 h-3.5" />
                  <span>Submit {currentScenario.name} for Planner Review</span>
                </>
              )}
            </button>

            <button
              onClick={() => onNavigate('production')}
              className="w-full py-2 px-3 text-xs text-[#565e74] hover:text-[#0b1c30] hover:bg-[#eff4ff] rounded transition-colors text-center cursor-pointer"
            >
              Back to Production Forecast →
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
