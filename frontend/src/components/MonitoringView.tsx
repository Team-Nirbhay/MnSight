import React, { useState } from 'react';
import { INITIAL_ASSETS, INITIAL_ALERTS } from '../data/mockData';
import { OperationalAsset, TelemetryAlert, ScreenId } from '../types';
import { ContentState } from './ContentState';
import {
  Radio,
  AlertTriangle,
  CheckCircle,
  Search,
  Filter,
  RefreshCw,
  Clock,
  HardHat,
  Truck,
  Wrench,
  TrendingUp,
} from 'lucide-react';

interface MonitoringViewProps {
  onNavigate: (screen: ScreenId) => void;
  onShowToast: (msg: string) => void;
  alerts: TelemetryAlert[];
  onAcknowledgeAlert: (id: string) => void;
}

export const MonitoringView: React.FC<MonitoringViewProps> = ({
  onNavigate,
  onShowToast,
  alerts,
  onAcknowledgeAlert,
}) => {
  const [assets, setAssets] = useState<OperationalAsset[]>(INITIAL_ASSETS);
  const [filterStatus, setFilterStatus] = useState<'All' | 'Online' | 'Attention' | 'Offline'>('All');
  const [searchTerm, setSearchTerm] = useState<string>('');

  const filteredAssets = assets.filter((asset) => {
    const matchesStatus = filterStatus === 'All' || asset.status === filterStatus;
    const matchesSearch =
      asset.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      asset.type.toLowerCase().includes(searchTerm.toLowerCase()) ||
      asset.location.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesStatus && matchesSearch;
  });

  const handleRefreshTelemetry = () => {
    onShowToast('Prepared demonstration telemetry refreshed.');
  };

  return (
    <div className="space-y-4">
      {/* Header bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-[#c7c4d7]/60">
        <div>
          <h1 className="text-xl font-bold text-[#0b1c30]">
            Asset Telemetry & Condition Monitoring
          </h1>
          <p className="text-xs text-[#565e74]">
            High-frequency sensor feeds from Balaghat crushing yard, haul fleets, and underground hoists
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleRefreshTelemetry}
            disabled={true}
            className="px-2.5 py-1 bg-slate-200 border border-[#c7c4d7] text-xs font-medium rounded flex items-center gap-1.5 transition-colors text-slate-500 cursor-not-allowed"
            aria-label="Sync feeds disabled because no live telemetry endpoint is connected"
          >
            <RefreshCw className="w-3.5 h-3.5 text-[#565e74]" />
            <span>Sync Feeds (Demo Disabled)</span>
          </button>
        </div>
      </div>

      {/* Active Alerts Banner / Stream */}
      <div className="space-y-2">
        <h2 className="text-xs font-semibold text-[#0b1c30] flex items-center gap-1.5">
          <AlertTriangle className="w-4 h-4 text-amber-600" />
          <span>DEMO TELEMETRY Anomalies ({alerts.filter((a) => !a.acknowledged).length} unacknowledged)</span>
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {alerts.map((alert) => (
            <div
              key={alert.id}
              className={`p-3 rounded-xl border flex flex-col justify-between transition-all ${
                alert.acknowledged
                  ? 'bg-[#f8f9ff] border-[#c7c4d7]/60 opacity-80'
                  : alert.severity === 'warning'
                  ? 'bg-amber-50 border-amber-200 shadow-xs'
                  : 'bg-red-50 border-red-200 shadow-xs'
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span
                    className={`w-2 h-2 rounded-full ${
                      alert.acknowledged
                        ? 'bg-slate-400'
                        : alert.severity === 'warning'
                        ? 'bg-amber-600 animate-ping'
                        : 'bg-red-600 animate-ping'
                    }`}
                  ></span>
                  <span className="font-semibold text-xs text-[#0b1c30]">
                    {alert.title}
                  </span>
                </div>
                <span className="font-mono text-[11px] text-[#565e74]">
                  {alert.time}
                </span>
              </div>

              <p className="text-xs text-[#464554] mt-1.5 leading-relaxed">
                {alert.description} (DEMO TELEMETRY)
              </p>

              <div className="mt-3 pt-2 border-t border-[#c7c4d7]/50 flex items-center justify-between text-xs">
                <span className="font-mono text-[11px] text-[#565e74]">
                  Trigger: {alert.sensorId} (DEMO SENSOR)
                </span>
                <button
                  onClick={() => onAcknowledgeAlert(alert.id)}
                  className={`px-2 py-0.5 rounded text-[11px] font-semibold transition-colors cursor-pointer ${
                    alert.acknowledged
                      ? 'bg-emerald-100 text-emerald-800'
                      : 'bg-white border border-[#c7c4d7] hover:bg-[#eff4ff] text-[#0b1c30]'
                  }`}
                >
                  {alert.acknowledged ? 'Acknowledged ✓' : 'Acknowledge'}
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Equipment Telemetry Matrix & Status Grid */}
      <div className="bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs space-y-4">
        {/* Filters and Search Bar */}
        <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[#c7c4d7]/60 text-xs">
          <div className="flex items-center gap-2">
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-[#565e74] absolute left-2.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search equipment or location..."
                aria-label="Search equipment or location"
                className="pl-8 pr-3 py-1 bg-[#f8f9ff] border border-[#c7c4d7] rounded-lg text-xs text-[#0b1c30] focus:outline-hidden w-48 sm:w-64"
              />
            </div>
          </div>

          <div className="flex items-center gap-1.5">
            {(['All', 'Online', 'Attention', 'Offline'] as const).map((status) => (
              <button
                key={status}
                onClick={() => setFilterStatus(status)}
                className={`px-2.5 py-1 rounded text-xs transition-colors cursor-pointer ${
                  filterStatus === status
                    ? 'bg-[#4338ca] text-white font-semibold'
                    : 'bg-[#f8f9ff] text-[#565e74] hover:text-[#0b1c30] border border-[#c7c4d7]'
                }`}
              >
                {status}
              </button>
            ))}
          </div>
        </div>

        {/* Asset Cards Grid */}
        {filteredAssets.length === 0 ? (
          <ContentState
            type="empty"
            title="No equipment found"
            message="No assets match the selected status and search. Clear the search or choose another status."
          />
        ) : <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {filteredAssets.map((asset) => {
            const isAttention = asset.status === 'Attention';
            const isOnline = asset.status === 'Online';
            return (
              <div
                key={asset.id}
                className="p-3.5 rounded-xl border border-[#c7c4d7] bg-[#f8f9ff] flex flex-col justify-between space-y-3 hover:border-[#2a14b4] transition-colors"
              >
                <div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <div className="w-7 h-7 rounded-lg bg-white border border-[#c7c4d7] flex items-center justify-center text-[#2a14b4]">
                        {asset.type.includes('Truck') ? (
                          <Truck className="w-4 h-4" />
                        ) : asset.type.includes('Excavator') ? (
                          <HardHat className="w-4 h-4" />
                        ) : (
                          <Wrench className="w-4 h-4" />
                        )}
                      </div>
                      <div>
                        <h3 className="text-xs font-bold text-[#0b1c30]">
                          {asset.name}
                        </h3>
                        <span className="text-[10px] text-[#565e74] block">
                          Prepared demonstration sensor feeds for Balaghat crushing yard, haul fleets, and underground hoists
                        </span>
                      </div>
                    </div>

                    <span
                      className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded ${
                        isAttention
                          ? 'bg-amber-100 text-amber-900 border border-amber-300'
                          : isOnline
                          ? 'bg-emerald-100 text-emerald-900 border border-emerald-300'
                          : 'bg-slate-200 text-slate-800'
                      }`}
                    >
                      {asset.status}
                    </span>
                  </div>

                  <div className="mt-2 text-xs space-y-1">
                    <div className="text-[#565e74]">
                      Location: <span className="text-[#0b1c30]">{asset.location}</span>
                    </div>
                    <div className="p-2 rounded bg-white border border-[#c7c4d7]/60 font-mono text-[11px] text-[#0b1c30]">
                      {asset.telemetryMetric} (DEMO TELEMETRY)
                    </div>
                  </div>
                </div>

                <div className="pt-2 border-t border-[#c7c4d7]/60 flex items-center justify-between text-xs">
                  <span className="text-[#565e74]">Health Index:</span>
                  <div className="flex items-center gap-2">
                    <div className="w-16 bg-slate-200 h-1.5 rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full ${
                          asset.healthScore > 85
                            ? 'bg-emerald-600'
                            : asset.healthScore > 70
                            ? 'bg-amber-500'
                            : 'bg-red-600'
                        }`}
                        style={{ width: `${asset.healthScore}%` }}
                      ></div>
                    </div>
                    <span className="font-mono font-bold text-[#0b1c30]">
                      {asset.healthScore}%
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>}
      </div>
    </div>
  );
};
