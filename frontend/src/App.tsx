import React, { useEffect, useState } from 'react';
import { ScreenId, MineFilter, ProspectivityArea, TelemetryAlert } from './types';
import { INITIAL_ALERTS } from './data/mockData';
import { TopNavBar } from './components/TopNavBar';
import { FilterToolbar } from './components/FilterToolbar';
import { Footer } from './components/Footer';
import { ExecutiveOverview } from './components/ExecutiveOverview';
import { ExplorationWorkspace } from './components/ExplorationWorkspace';
import { ProductionForecast } from './components/ProductionForecast';
import { RiskAnalysis } from './components/RiskAnalysis';
import { RecommendationsView } from './components/RecommendationsView';
import { MonitoringView } from './components/MonitoringView';
import { SystemView } from './components/SystemView';
import { DrillPlanModal, HelpModal, NotificationDrawer } from './components/Modals';

export function App() {
  const [currentScreen, setCurrentScreen] = useState<ScreenId>('overview');
  const [isDarkMode, setIsDarkMode] = useState<boolean>(() => {
    const savedTheme = window.localStorage.getItem('mnsight-theme');
    if (savedTheme) return savedTheme === 'dark';
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  });
  const [filter, setFilter] = useState<MineFilter>({
    mine: 'Balaghat Block-7',
    region: 'Central Manganese Belt - Madhya Pradesh',
    period: 'Q1 2026 — Week 11 (Mar 9–15)',
    isDemo: true,
  });

  const [alerts, setAlerts] = useState<TelemetryAlert[]>(INITIAL_ALERTS);
  const [toastMessage, setToastMessage] = useState<string | null>(null);
  const [drillPlanArea, setDrillPlanArea] = useState<ProspectivityArea | null>(null);
  const [isHelpOpen, setIsHelpOpen] = useState<boolean>(false);
  const [isNotificationsOpen, setIsNotificationsOpen] = useState<boolean>(false);
  const [riskAlertActive, setRiskAlertActive] = useState<boolean>(true);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => {
      setToastMessage((prev) => (prev === msg ? null : prev));
    }, 3500);
  };

  const handleFilterChange = (newFilter: Partial<MineFilter>) => {
    setFilter((prev) => ({ ...prev, ...newFilter }));
    showToast(`Filter updated: ${Object.values(newFilter).join(', ')}`);
  };

  const handleResetFilters = () => {
    setFilter({
      mine: 'Balaghat Block-7',
      region: 'Central Manganese Belt - Madhya Pradesh',
      period: 'Q1 2026 — Week 11 (Mar 9–15)',
      isDemo: true,
    });
    showToast('Filters reset to Balaghat Block-7 baseline.');
  };

  const handleAcknowledgeAlert = (id: string) => {
    setAlerts((prev) =>
      prev.map((a) => (a.id === id ? { ...a, acknowledged: !a.acknowledged } : a))
    );
  };

  const unacknowledgedCount = alerts.filter((a) => !a.acknowledged).length;

  useEffect(() => {
    window.localStorage.setItem('mnsight-theme', isDarkMode ? 'dark' : 'light');
    document.documentElement.style.colorScheme = isDarkMode ? 'dark' : 'light';
  }, [isDarkMode]);

  const handleOpenNotifications = () => {
    setAlerts([]);
    setIsNotificationsOpen(true);
  };

  return (
    <div className={`min-h-screen flex flex-col bg-[#f8f9ff] text-[#0b1c30] antialiased ${isDarkMode ? 'dark-simulated' : ''}`}>
      {/* Toast Notification */}
      {toastMessage && (
        <div className="fixed bottom-12 right-6 z-50 bg-[#0b1c30] text-white text-xs px-4 py-2.5 rounded-lg shadow-xl border border-slate-700 flex items-center gap-2 animate-in fade-in slide-in-from-bottom-2 duration-150">
          <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Persistent Global Header & Nav */}
      <TopNavBar
        currentScreen={currentScreen}
        onNavigate={(screen) => setCurrentScreen(screen)}
        isDarkMode={isDarkMode}
        onToggleTheme={() => {
          setIsDarkMode(!isDarkMode);
          showToast(!isDarkMode ? 'Dark theme active' : 'Light theme active');
        }}
        unacknowledgedAlertsCount={unacknowledgedCount}
        showRiskAlert={riskAlertActive}
        onOpenNotifications={handleOpenNotifications}
        onOpenHelp={() => setIsHelpOpen(true)}
      />

      {/* Main Container */}
      <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 py-4 space-y-4">
        {/* Contextual Filter Toolbar */}
        <FilterToolbar
          filter={filter}
          onFilterChange={handleFilterChange}
          onReset={handleResetFilters}
          extraMeta="Model: Prophet-ARIMA v2.4 • Ingest: SCADA-Active"
        />

        {/* Screen Switcher */}
        {currentScreen === 'overview' && (
          <ExecutiveOverview onNavigate={(screen) => setCurrentScreen(screen)} />
        )}

        {currentScreen === 'exploration' && (
          <ExplorationWorkspace
            onOpenDrillPlanModal={(area) => setDrillPlanArea(area)}
            onShowToast={showToast}
          />
        )}

        {currentScreen === 'production' && (
          <ProductionForecast
            onNavigate={(screen) => setCurrentScreen(screen)}
            onShowToast={showToast}
          />
        )}

        {currentScreen === 'risk' && (
          <RiskAnalysis
            onNavigate={(screen) => setCurrentScreen(screen)}
            onShowToast={showToast}
            riskAcknowledged={!riskAlertActive}
            onRiskAcknowledged={(acknowledged) => setRiskAlertActive(!acknowledged)}
          />
        )}

        {currentScreen === 'recommendations' && (
          <RecommendationsView
            onNavigate={(screen) => setCurrentScreen(screen)}
            onShowToast={showToast}
          />
        )}

        {currentScreen === 'monitoring' && (
          <MonitoringView
            onNavigate={(screen) => setCurrentScreen(screen)}
            onShowToast={showToast}
            alerts={alerts}
            onAcknowledgeAlert={handleAcknowledgeAlert}
          />
        )}

        {currentScreen === 'system' && (
          <SystemView
            onNavigate={(screen) => setCurrentScreen(screen)}
            onShowToast={showToast}
          />
        )}
      </main>

      {/* Global Footer */}
      <Footer onQuickNav={(screen) => setCurrentScreen(screen)} />

      {/* Modals */}
      <DrillPlanModal
        area={drillPlanArea}
        onClose={() => setDrillPlanArea(null)}
        onShowToast={showToast}
      />

      <HelpModal
        isOpen={isHelpOpen}
        onClose={() => setIsHelpOpen(false)}
      />

      <NotificationDrawer
        isOpen={isNotificationsOpen}
        onClose={() => setIsNotificationsOpen(false)}
        alerts={alerts}
        onAcknowledge={handleAcknowledgeAlert}
        onShowToast={showToast}
      />
    </div>
  );
}

export default App;
