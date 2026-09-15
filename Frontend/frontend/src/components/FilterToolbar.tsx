import React from 'react';
import { RotateCcw, MapPin, Calendar, Database } from 'lucide-react';
import { MineFilter } from '../types';
import { REPORTING_PERIODS } from '../utils/uiState';

interface FilterToolbarProps {
  filter: MineFilter;
  onFilterChange: (newFilter: Partial<MineFilter>) => void;
  onReset: () => void;
  extraMeta?: string;
}

export const FilterToolbar: React.FC<FilterToolbarProps> = ({
  filter,
  onFilterChange,
  onReset,
  extraMeta,
}) => {
  return (
    <section
      aria-label="Operational Filters"
      className="bg-white border border-[#c7c4d7] rounded-xl p-2.5 flex flex-wrap items-center justify-between gap-2.5 shadow-xs"
    >
      <div className="flex flex-wrap items-center gap-2">
        {/* Mine selection */}
        <div className="flex items-center gap-1.5 px-2.5 py-1 bg-[#f8f9ff] border border-[#c7c4d7] rounded-lg text-xs">
          <MapPin className="w-3.5 h-3.5 text-[#565e74]" />
          <span className="text-[#464554]">Mine:</span>
          <select
            value={filter.mine}
            onChange={(e) => onFilterChange({ mine: e.target.value })}
            aria-label="Select mine"
            className="font-semibold text-[#0b1c30] bg-transparent focus:outline-hidden cursor-pointer"
          >
            <option value="Balaghat Block-7">Balaghat Block-7</option>
            <option value="Balaghat Block-4 (Deep)">Balaghat Block-4 (Deep)</option>
            <option value="Tirodi North-West">Tirodi North-West</option>
          </select>
          <span className="bg-emerald-100 text-emerald-800 text-[10px] font-semibold px-1 rounded">
            Active
          </span>
        </div>

        {/* Region */}
        <div className="flex items-center gap-1.5 px-2.5 py-1 bg-[#f8f9ff] border border-[#c7c4d7] rounded-lg text-xs">
          <span className="text-[#464554]">Region:</span>
          <select
            value={filter.region}
            onChange={(e) => onFilterChange({ region: e.target.value })}
            aria-label="Select region"
            className="text-[#0b1c30] font-medium bg-transparent focus:outline-hidden cursor-pointer"
          >
            <option value="Central Manganese Belt - Madhya Pradesh">
              Central Manganese Belt - Madhya Pradesh
            </option>
            <option value="Southern Sausar Arc">Southern Sausar Arc</option>
            <option value="Nagpur-Bhandara Splay">Nagpur-Bhandara Splay</option>
          </select>
        </div>

        {/* Period */}
        <div className="flex items-center gap-1.5 px-2.5 py-1 bg-[#f8f9ff] border border-[#c7c4d7] rounded-lg text-xs">
          <Calendar className="w-3.5 h-3.5 text-[#565e74]" />
          <span className="text-[#464554]">Period:</span>
          <select value={filter.period} onChange={(e) => onFilterChange({ period: e.target.value })} aria-label="Select reporting period" className="text-[#0b1c30] font-medium font-mono text-xs bg-transparent focus:outline-hidden cursor-pointer">
            {REPORTING_PERIODS.map((period) => <option key={period} value={period}>{period}</option>)}
          </select>
        </div>

        {/* Demonstration data tag */}
        <div className="flex items-center gap-1 px-2.5 py-1 bg-amber-50 border border-amber-200 text-amber-800 rounded-lg text-xs">
          <Database className="w-3 h-3 text-amber-700" />
          <span>Demonstration data</span>
        </div>

        {extraMeta && (
          <span className="text-xs text-[#565e74] hidden xl:inline-block pl-2 border-l border-[#c7c4d7]/60">
            {extraMeta}
          </span>
        )}
      </div>

      <div className="flex items-center gap-2">
        <button
          type="button"
          onClick={onReset}
          className="flex items-center gap-1 text-xs text-[#565e74] hover:text-[#0b1c30] px-2.5 py-1 rounded hover:bg-[#eff4ff] transition-colors duration-150"
          title="Reset back to Balaghat Block-7 baseline"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>Reset filters</span>
        </button>
      </div>
    </section>
  );
};
