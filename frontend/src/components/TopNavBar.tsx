import React from 'react';
import { ScreenId } from '../types';
import {
  Layers,
  Moon,
  Sun,
  Bell,
  HelpCircle,
} from 'lucide-react';

interface TopNavBarProps {
  currentScreen: ScreenId;
  onNavigate: (screen: ScreenId) => void;
  isDarkMode: boolean;
  onToggleTheme: () => void;
  unacknowledgedAlertsCount: number;
  showRiskAlert: boolean;
  onOpenNotifications: () => void;
  onOpenHelp: () => void;
}

export const TopNavBar: React.FC<TopNavBarProps> = ({
  currentScreen,
  onNavigate,
  isDarkMode,
  onToggleTheme,
  unacknowledgedAlertsCount,
  showRiskAlert,
  onOpenNotifications,
  onOpenHelp,
}) => {
  const navItems: { id: ScreenId; label: string }[] = [
    { id: 'overview', label: 'Overview' },
    { id: 'exploration', label: 'Exploration' },
    { id: 'production', label: 'Production' },
    { id: 'risk', label: 'Risk' },
    { id: 'recommendations', label: 'Recommendations' },
    { id: 'monitoring', label: 'Monitoring' },
    { id: 'system', label: 'System' },
  ];

  return (
    <header className="flex flex-col w-full border-b border-[#c7c4d7] bg-white sticky top-0 z-30 shadow-xs">
      {/* Upper Bar */}
      <div className="flex items-center justify-between px-4 sm:px-6 py-2 border-b border-[#c7c4d7]/60">
        <div className="flex items-center gap-3">
          <button
            type="button"
            aria-label="Go to overview"
            onClick={() => onNavigate('overview')}
            className="flex items-center gap-2 cursor-pointer group bg-transparent border-0"
          >
            <div className="w-7 h-7 rounded-lg bg-[#4338ca] flex items-center justify-center text-white shadow-xs group-hover:bg-[#2a14b4] transition-colors">
              <Layers className="w-4 h-4" />
            </div>
            <span className="text-base font-semibold tracking-tight text-[#0b1c30]">
              MnSight
            </span>
          </button>
          <span className="text-[#464554] text-xs hidden sm:inline-block">/</span>
          <span className="text-[#464554] text-xs hidden md:inline-block">
            Exploration and Production Intelligence
          </span>
          <span className="bg-[#dae2fd] text-[#5c647a] font-mono text-xs px-2 py-0.5 rounded border border-[#c7c4d7]/60">
            Demo Environment
          </span>
        </div>

        <div className="flex items-center gap-3 sm:gap-4">
          <div className="flex items-center gap-1.5 px-2.5 py-1 bg-[#f8f9ff] rounded border border-[#c7c4d7]/60">
            <span className="w-2 h-2 rounded-full bg-emerald-600 animate-pulse"></span>
            <span className="text-xs text-[#0b1c30] font-medium hidden sm:inline">
              Operational (Demo)
            </span>
          </div>

          <div className="flex items-center gap-1 text-[#464554]">
            <button
              onClick={onToggleTheme}
              aria-label={isDarkMode ? 'Switch to light mode' : 'Switch to dark mode'}
              className="p-1.5 hover:bg-[#eff4ff] rounded transition-colors duration-150"
              title={isDarkMode ? 'Dark mode active' : 'Light mode active'}
            >
              {isDarkMode ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
            </button>
            <button
              onClick={onOpenNotifications}
              aria-label="Notifications"
              className="p-1.5 hover:bg-[#eff4ff] rounded transition-colors duration-150 relative"
              title="Notifications"
            >
              <Bell className="w-4 h-4" />
              {unacknowledgedAlertsCount > 0 && (
                <span className="absolute top-1 right-1 w-2 h-2 bg-[#ba1a1a] rounded-full ring-2 ring-white"></span>
              )}
            </button>
            <button
              onClick={onOpenHelp}
              aria-label="Help"
              className="p-1.5 hover:bg-[#eff4ff] rounded transition-colors duration-150"
              title="Documentation & Guide"
            >
              <HelpCircle className="w-4 h-4" />
            </button>
          </div>

          <div className="flex items-center gap-2 pl-2 border-l border-[#c7c4d7]/60">
            <div className="w-7 h-7 rounded-full bg-[#dce9ff] border border-[#c7c4d7] flex items-center justify-center text-xs text-[#2a14b4] font-semibold">
              BM
            </div>
            <div className="hidden lg:flex flex-col text-left">
              <span className="text-xs font-medium text-[#0b1c30] leading-tight">
                Balaghat Mine Team
              </span>
              <span className="text-[11px] text-[#565e74] leading-tight">
                Operational Engineer
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <nav
        aria-label="Global Primary Navigation"
        className="flex items-center px-4 sm:px-6 overflow-x-auto space-x-6 text-xs sm:text-sm font-medium"
      >
        {navItems.map((item) => {
          const isActive = currentScreen === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onNavigate(item.id)}
              className={`py-2 px-1 border-b-2 transition-all duration-150 whitespace-nowrap ${
                isActive
                  ? 'border-[#2a14b4] text-[#2a14b4] font-semibold'
                  : 'border-transparent text-[#565e74] hover:text-[#0b1c30] hover:border-[#c7c4d7]'
              }`}
            >
              {item.label}
              {item.id === 'risk' && showRiskAlert && (
                <span
                  className="ml-1.5 w-1.5 h-1.5 inline-block rounded-full bg-[#ba1a1a]"
                  aria-label="Unacknowledged risk alert"
                ></span>
              )}
            </button>
          );
        })}
      </nav>
    </header>
  );
};
