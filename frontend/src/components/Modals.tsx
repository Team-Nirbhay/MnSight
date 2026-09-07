import React, { useEffect } from 'react';
import { ProspectivityArea, TelemetryAlert } from '../types';
import { downloadFile, rowsToCsv } from '../utils/fileExport';
import {
  X,
  FileText,
  HelpCircle,
  Bell,
  CheckCircle,
  Download,
  AlertTriangle,
  Compass,
} from 'lucide-react';

interface DrillPlanModalProps {
  area: ProspectivityArea | null;
  onClose: () => void;
  onShowToast: (msg: string) => void;
}

export const DrillPlanModal: React.FC<DrillPlanModalProps> = ({
  area,
  onClose,
  onShowToast,
}) => {
  useEffect(() => {
    if (!area) return;
    const closeOnEscape = (event: KeyboardEvent) => event.key === 'Escape' && onClose();
    window.addEventListener('keydown', closeOnEscape);
    return () => window.removeEventListener('keydown', closeOnEscape);
  }, [area, onClose]);

  if (!area) return null;

  const handleDownloadPlan = () => {
    const headers = ['Proposed Hole', 'Depth (m)', 'Dip', 'Azimuth', 'Target Area', 'Coordinates'];
    const rows = [
      ['BH-26-01', 120, '-60 degrees', '140 degrees SE', area.name, area.coordinates],
      ['BH-26-02 (Apex)', 150, '-65 degrees', '142 degrees SE', area.name, area.coordinates],
      ['BH-26-03', 110, '-55 degrees', '138 degrees SE', area.name, area.coordinates],
    ];
    downloadFile(
      rowsToCsv(headers, rows),
      `MnSight_${area.code}_Drill_Execution_Sheet.csv`,
      'text/csv;charset=utf-8',
    );
    onShowToast(`Downloaded diamond drillhole execution schedule for ${area.name}.`);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-xs p-4">
      <div role="dialog" aria-modal="true" aria-labelledby="drill-plan-title" className="bg-white border border-[#c7c4d7] rounded-xl max-w-lg w-full p-5 shadow-xl space-y-4 animate-in fade-in zoom-in-95 duration-150">
        <div className="flex items-center justify-between pb-3 border-b border-[#c7c4d7]/60">
          <div className="flex items-center gap-2">
            <FileText className="w-5 h-5 text-[#2a14b4]" />
            <h2 id="drill-plan-title" className="text-base font-bold text-[#0b1c30]">
              Exploration Diamond Drill Plan — {area.name} ({area.code})
            </h2>
          </div>
          <button
            onClick={onClose}
            type="button"
            aria-label="Close drill plan"
            className="p-1 hover:bg-[#eff4ff] rounded text-[#565e74] hover:text-[#0b1c30]"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="space-y-3 text-xs">
          <div className="p-3 bg-[#eff4ff] rounded-lg border border-[#c7c4d7]/70 flex justify-between items-center">
            <div>
              <span className="text-[#565e74] block">Prospectivity Rating</span>
              <span className="font-mono text-xl font-bold text-[#2a14b4]">
                {Math.round(area.index * 100)}/100 ({area.priority})
              </span>
            </div>
            <span className="font-mono text-xs bg-white text-[#005137] border border-emerald-300 px-2 py-1 rounded font-semibold">
              {area.confidence}
            </span>
          </div>

          <div className="space-y-1">
            <span className="font-semibold text-[#0b1c30]">Target Location & Coordinates:</span>
            <p className="text-[#464554] font-mono">{area.location} • {area.coordinates}</p>
          </div>

          <div className="space-y-1">
            <span className="font-semibold text-[#0b1c30]">Depth Window & Overburden:</span>
            <p className="text-[#464554] font-mono">{area.depthEstimate}</p>
          </div>

          {/* Drill Program Table */}
          <div className="border border-[#c7c4d7] rounded-lg overflow-hidden">
            <table className="w-full text-left text-[11px] font-mono">
              <thead className="bg-[#f8f9ff] text-[#565e74] border-b border-[#c7c4d7]">
                <tr>
                  <th className="p-2">Proposed Hole</th>
                  <th className="p-2">Depth (m)</th>
                  <th className="p-2">Dip</th>
                  <th className="p-2">Azimuth</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#c7c4d7]/50 text-[#0b1c30]">
                <tr>
                  <td className="p-2 font-bold">BH-26-01</td>
                  <td className="p-2">120m</td>
                  <td className="p-2">-60°</td>
                  <td className="p-2">140° SE</td>
                </tr>
                <tr>
                  <td className="p-2 font-bold">BH-26-02 (Apex)</td>
                  <td className="p-2">150m</td>
                  <td className="p-2">-65°</td>
                  <td className="p-2">142° SE</td>
                </tr>
                <tr>
                  <td className="p-2 font-bold">BH-26-03</td>
                  <td className="p-2">110m</td>
                  <td className="p-2">-55°</td>
                  <td className="p-2">138° SE</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div className="pt-3 border-t border-[#c7c4d7]/60 flex items-center justify-end gap-2">
          <button
            onClick={onClose}
            type="button"
            className="px-3 py-1.5 border border-[#c7c4d7] hover:bg-[#eff4ff] text-xs font-medium rounded text-[#0b1c30] cursor-pointer"
          >
            Close
          </button>
          <button
            onClick={handleDownloadPlan}
            type="button"
            className="px-3 py-1.5 bg-[#4338ca] hover:bg-[#2a14b4] text-white text-xs font-semibold rounded flex items-center gap-1.5 shadow-xs cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Download Drill Execution Sheet</span>
          </button>
        </div>
      </div>
    </div>
  );
};

interface HelpModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const HelpModal: React.FC<HelpModalProps> = ({ isOpen, onClose }) => {
  useEffect(() => {
    if (!isOpen) return;
    const closeOnEscape = (event: KeyboardEvent) => event.key === 'Escape' && onClose();
    window.addEventListener('keydown', closeOnEscape);
    return () => window.removeEventListener('keydown', closeOnEscape);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-xs p-4">
      <div role="dialog" aria-modal="true" aria-labelledby="help-title" className="bg-white border border-[#c7c4d7] rounded-xl max-w-lg w-full p-5 shadow-xl space-y-4 animate-in fade-in zoom-in-95 duration-150">
        <div className="flex items-center justify-between pb-3 border-b border-[#c7c4d7]/60">
          <div className="flex items-center gap-2">
            <HelpCircle className="w-5 h-5 text-[#2a14b4]" />
            <h2 id="help-title" className="text-base font-bold text-[#0b1c30]">
              MnSight Prototype User Guide
            </h2>
          </div>
          <button
            onClick={onClose}
            type="button"
            aria-label="Close help"
            className="p-1 hover:bg-[#eff4ff] rounded text-[#565e74] hover:text-[#0b1c30]"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="space-y-3 text-xs text-[#464554] leading-relaxed">
          <p>
            Welcome to <strong>MnSight</strong>, the mining intelligence platform for manganese ore exploration prospectivity, production run-rate forecasting, shortfall risk screening, and operational mitigation scenarios.
          </p>

          <div className="space-y-2">
            <div className="p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
              <strong className="text-[#0b1c30] block">1. Executive Overview:</strong>
              High-level operational cockpit uniting key run-rate indicators, geological map summary, and planner-review recommendation scenarios.
            </div>

            <div className="p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
              <strong className="text-[#0b1c30] block">2. Exploration Workspace:</strong>
              Interactive GIS mapping for Balaghat Sector 4 & 7. Toggle lithology, magnetics, gravity, and drillhole layers, and inspect evidence fusion scores for Area A, B, and C.
            </div>

            <div className="p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
              <strong className="text-[#0b1c30] block">3. Production Forecast:</strong>
              Interactive 14-week time-series run-rate trajectory showing historical actuals and forward forecast dip at Week 12 (-130 tonnes).
            </div>

            <div className="p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
              <strong className="text-[#0b1c30] block">4. Risk Screening:</strong>
              Critical evaluation of primary jaw crusher downtime and haulage degradation against statutory 1,000t quotas, with compliance acknowledgement.
            </div>

            <div className="p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
              <strong className="text-[#0b1c30] block">5. Recommendations Simulator:</strong>
              Simulate operational scenarios (High-Grade Blend vs. Haulage Surge) to recover deficit yield.
            </div>
          </div>
        </div>

        <div className="pt-3 border-t border-[#c7c4d7]/60 flex justify-end">
          <button
            onClick={onClose}
            type="button"
            className="px-4 py-1.5 bg-[#4338ca] hover:bg-[#2a14b4] text-white text-xs font-semibold rounded cursor-pointer"
          >
            Got it
          </button>
        </div>
      </div>
    </div>
  );
};

interface NotificationDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  alerts: TelemetryAlert[];
  onAcknowledge: (id: string) => void;
  onShowToast: (msg: string) => void;
}

export const NotificationDrawer: React.FC<NotificationDrawerProps> = ({
  isOpen,
  onClose,
  alerts,
  onAcknowledge,
  onShowToast,
}) => {
  useEffect(() => {
    if (!isOpen) return;
    const closeOnEscape = (event: KeyboardEvent) => event.key === 'Escape' && onClose();
    window.addEventListener('keydown', closeOnEscape);
    return () => window.removeEventListener('keydown', closeOnEscape);
  }, [isOpen, onClose]);

  if (!isOpen) return null;
  const unreadAlerts = alerts.filter((alert) => !alert.acknowledged);

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/30 backdrop-blur-xs">
      <div role="dialog" aria-modal="true" aria-labelledby="notifications-title" className="bg-white border-l border-[#c7c4d7] w-full max-w-sm h-full p-4 flex flex-col justify-between shadow-2xl animate-in slide-in-from-right duration-200">
        <div className="space-y-3">
          <div className="flex items-center justify-between pb-3 border-b border-[#c7c4d7]/60">
            <div className="flex items-center gap-2">
              <Bell className="w-4 h-4 text-[#2a14b4]" />
              <h2 id="notifications-title" className="text-sm font-bold text-[#0b1c30]">
                Operational Notifications
              </h2>
            </div>
            <button
              onClick={onClose}
              type="button"
              aria-label="Close notifications"
              className="p-1 hover:bg-[#eff4ff] rounded text-[#565e74]"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="space-y-2">
            {unreadAlerts.length === 0 && <div className="rounded-lg border border-[#c7c4d7] bg-[#f8f9ff] p-6 text-center text-xs text-[#565e74]">You are all caught up. No unread notifications.</div>}
            {unreadAlerts.map((alert) => (
              <div
                key={alert.id}
                className={`p-3 rounded-lg border text-xs space-y-1.5 ${
                  alert.acknowledged
                    ? 'bg-[#f8f9ff] border-[#c7c4d7]/60 opacity-70'
                    : 'bg-red-50/70 border-red-200'
                }`}
              >
                <div className="flex items-center justify-between font-bold text-[#0b1c30]">
                  <span>{alert.title}</span>
                  <span className="font-mono text-[10px] text-[#565e74]">{alert.time}</span>
                </div>
                <p className="text-[#464554] text-[11px] leading-relaxed">
                  {alert.description}
                </p>
                <div className="pt-1 flex items-center justify-between">
                  <span className="font-mono text-[10px] text-[#565e74]">{alert.sensorId}</span>
                  {!alert.acknowledged ? (
                    <button
                      type="button"
                      onClick={() => {
                        onAcknowledge(alert.id);
                        onShowToast(`Acknowledged ${alert.title}`);
                      }}
                      className="text-[11px] text-[#4338ca] font-semibold hover:underline cursor-pointer"
                    >
                      Acknowledge
                    </button>
                  ) : (
                    <span className="text-[10px] text-emerald-800 font-semibold">Acknowledged ✓</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="pt-3 border-t border-[#c7c4d7]/60">
          <button
            onClick={onClose}
            type="button"
            className="w-full py-1.5 bg-[#eff4ff] hover:bg-[#dce9ff] text-[#2a14b4] text-xs font-semibold rounded"
          >
            Dismiss
          </button>
        </div>
      </div>
    </div>
  );
};
