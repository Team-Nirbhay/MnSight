import React, { useEffect, useState } from 'react';
import { PROSPECTIVITY_AREAS } from '../data/mockData';
import { ProspectivityArea, ProspectivityResult } from '../types';
import { loadProspectivity } from '../services/dashboardApi';
import { downloadFile, rowsToCsv, rowsToExcelHtml } from '../utils/fileExport';
import {
  Compass,
  Layers,
  ZoomIn,
  ZoomOut,
  RotateCcw,
  CheckCircle,
  Download,
  FileText,
  AlertTriangle,
  Info,
  MapPin,
  Crosshair,
} from 'lucide-react';

interface ExplorationWorkspaceProps {
  onOpenDrillPlanModal: (area: ProspectivityArea) => void;
  onShowToast: (msg: string) => void;
}

export const ExplorationWorkspace: React.FC<ExplorationWorkspaceProps> = ({
  onOpenDrillPlanModal,
  onShowToast,
}) => {
  const [selectedAreaId, setSelectedAreaId] = useState<string>('area-a');
  const [zoomLevel, setZoomLevel] = useState<number>(1);
  const [prospectivityResults, setProspectivityResults] = useState<ProspectivityResult[]>([]);
  const [prospectivityMode, setProspectivityMode] = useState<'live' | 'demo'>('demo');
  const [selectedCell, setSelectedCell] = useState<ProspectivityResult | null>(null);

  useEffect(() => {
    let active = true;
    void loadProspectivity()
      .then((res) => {
        if (!active) return;
        setProspectivityResults(res.data);
        setProspectivityMode(res.mode);
        if (res.data.length > 0) setSelectedCell(res.data[0]);
      })
      .catch(() => {});
    return () => { active = false; };
  }, []);

  const [showLithology, setShowLithology] = useState<boolean>(true);
  const [showMagnetics, setShowMagnetics] = useState<boolean>(true);
  const [showGravity, setShowGravity] = useState<boolean>(false);
  const [showDrillholes, setShowDrillholes] = useState<boolean>(true);
  const [basemap, setBasemap] = useState<'shaded' | 'satellite'>('shaded');
  const [reviewedAreas, setReviewedAreas] = useState<Record<string, boolean>>({
    'area-a': false,
    'area-b': false,
    'area-c': false,
  });
  const [hoveredBorehole, setHoveredBorehole] = useState<string | null>(null);

  const selectedArea =
    PROSPECTIVITY_AREAS.find((a) => a.id === selectedAreaId) || PROSPECTIVITY_AREAS[0];

  const handleMarkReview = (id: string) => {
    setReviewedAreas((prev) => ({ ...prev, [id]: !prev[id] }));
    const nextState = !reviewedAreas[id];
    onShowToast(
      nextState
        ? `${selectedArea.name} flagged for senior geologist review and core logging verification.`
        : `${selectedArea.name} review flag removed.`
    );
  };

  const geoHeaders = [
    'Area Name', 'Area Code', 'Prospectivity Score', 'Priority', 'Confidence',
    'Location', 'Coordinates', 'Area (km2)', 'Depth Estimate',
    'Structural Lineaments (%)', 'Magnetic Anomaly (%)',
    'Geochemical Assays (%)', 'Historical Core Proximity (%)',
    'Geometry Type', 'Geometry WKT',
  ];
  const polygonWkt = 'POLYGON((80.201 21.901, 80.215 21.905, 80.225 21.895, 80.210 21.885, 80.201 21.901))';
  const geoRows = [[
    selectedArea.name,
    selectedArea.code,
    Math.round(selectedArea.index * 100),
    selectedArea.priority,
    selectedArea.confidence,
    selectedArea.location,
    selectedArea.coordinates,
    selectedArea.areaKm2,
    selectedArea.depthEstimate,
    selectedArea.evidence.structuralLineaments,
    selectedArea.evidence.magneticHighAnomaly,
    selectedArea.evidence.geochemicalAssays,
    selectedArea.evidence.historicalCoreProximity,
    'Polygon',
    polygonWkt,
  ]];

  const handleExportGeoCSV = () => {
    downloadFile(
      rowsToCsv(geoHeaders, geoRows),
      `Balaghat_${selectedArea.code}_Prospectivity_Geo.csv`,
      'text/csv;charset=utf-8',
    );
    onShowToast(`Exported ${selectedArea.code} geographic data as CSV.`);
  };

  const handleExportGeoExcel = () => {
    downloadFile(
      rowsToExcelHtml(geoHeaders, geoRows),
      `Balaghat_${selectedArea.code}_Prospectivity_Geo.xls`,
      'application/vnd.ms-excel;charset=utf-8',
    );
    onShowToast(`Exported ${selectedArea.code} geographic data for Excel.`);
  };

  return (
    <div className="space-y-4">
      {/* Header bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-[#c7c4d7]/60">
        <div>
          <h1 className="text-xl font-bold text-[#0b1c30]">
            Exploration Prospectivity Workspace
          </h1>
          <p className="text-xs text-[#565e74]">
            Geological anomaly screening, multi-layer GIS evidence fusion, and target prioritization for Balaghat Sector 4 & 7
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded bg-[#dae2fd] text-[#565e74] text-xs font-mono border border-[#c7c4d7]">
            <MapPin className="w-3.5 h-3.5 text-[#2a14b4]" />
            Balaghat Quadrant 64C/5
          </span>
        </div>
      </div>

      {/* MT4 SYNTHETIC DEMO INTEGRATION BANNER */}
      <div className="bg-amber-50 border border-amber-300 rounded-xl p-3.5 flex items-start gap-3 text-xs text-amber-950 shadow-xs">
        <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
        <div className="space-y-1 w-full">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-bold text-amber-900">
              <span className="px-2 py-0.5 rounded bg-amber-200 text-amber-900 border border-amber-400 text-[10px] uppercase tracking-wider font-extrabold">
                DEMO / SYNTHETIC MODEL
              </span>
              <span>MT4 Synthetic Demo Model — NOT VALIDATED GEOLOGICAL PROSPECTIVITY ({prospectivityMode === 'live' ? 'Live API' : 'Fallback Fixture'})</span>
            </div>
            <span className="text-[11px] font-mono text-amber-800">
              Contract: ProspectivityResult v{String(prospectivityResults[0]?.schema_version || '1.0')}
            </span>
          </div>
          <div className="flex flex-wrap items-center gap-2 pt-0.5 pb-0.5">
            <span className="px-1.5 py-0.5 rounded bg-rose-100 text-rose-800 border border-rose-300 text-[10px] font-bold">
              REAL MODE STATUS
            </span>
            <span className="text-rose-900 font-semibold text-[11px]">
              Prospectivity training blocked — verified ground truth pending. (P=0, N=0 verified in-grid)
            </span>
          </div>
          <p className="text-amber-800 leading-relaxed">
            <strong>NOT VALIDATED GEOLOGICAL PROSPECTIVITY.</strong> Predictions are generated from synthetic training fixtures strictly to demonstrate the end-to-end software integration (GIS Grid → ML Training → Model Artifact → Backend FastAPI → Frontend React UI). The synthetic demo heuristic is intentionally feature-derived (using iron oxide, elevation, and slope) solely to verify software pipeline execution, not to assert geological validation or model accuracy. Zero authoritative public in-grid ground-truth boreholes exist for the Bharveli 357-cell grid.
          </p>
          {prospectivityResults.length > 0 && (
            <div className="flex flex-wrap items-center gap-4 pt-1 text-[11px] text-amber-900 font-medium">
              <span>Feature Grid Cells: <strong className="font-mono">{prospectivityResults.length}</strong></span>
              <span>Model Artifact: <strong className="font-mono">{prospectivityResults[0]?.model_version || 'mt4-demo-rf-v1'}</strong></span>
              <span>Selected Cell: <strong className="font-mono">{selectedCell?.record_id || 'CELL_0001'}</strong> ({selectedCell?.prospectivity_score ?? 0.0}% - {selectedCell?.prospectivity_class || 'LOW'})</span>
            </div>
          )}
        </div>
      </div>

      {/* Main Split Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">

        {/* Left Column: Interactive GIS Geological Canvas (8 cols) */}
        <div className="lg:col-span-8 bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs flex flex-col space-y-3">
          {/* GIS Controls & Layer Selectors */}
          <div className="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-[#c7c4d7]/60 text-xs">
            {/* Layer toggles */}
            <div className="flex flex-wrap items-center gap-2">
              <button
                onClick={() => setShowLithology(!showLithology)}
                className={`px-2.5 py-1 rounded border transition-colors flex items-center gap-1 cursor-pointer ${
                  showLithology
                    ? 'bg-[#eff4ff] border-[#4338ca] text-[#2a14b4] font-medium'
                    : 'bg-white border-[#c7c4d7] text-[#565e74]'
                }`}
              >
                <Layers className="w-3.5 h-3.5" />
                <span>Lithology</span>
              </button>

              <button
                onClick={() => setShowMagnetics(!showMagnetics)}
                className={`px-2.5 py-1 rounded border transition-colors flex items-center gap-1 cursor-pointer ${
                  showMagnetics
                    ? 'bg-[#eff4ff] border-[#4338ca] text-[#2a14b4] font-medium'
                    : 'bg-white border-[#c7c4d7] text-[#565e74]'
                }`}
              >
                <Crosshair className="w-3.5 h-3.5" />
                <span>Magnetics (RTP)</span>
              </button>

              <button
                onClick={() => setShowGravity(!showGravity)}
                className={`px-2.5 py-1 rounded border transition-colors flex items-center gap-1 cursor-pointer ${
                  showGravity
                    ? 'bg-[#eff4ff] border-[#4338ca] text-[#2a14b4] font-medium'
                    : 'bg-white border-[#c7c4d7] text-[#565e74]'
                }`}
              >
                <span>Gravity Gradient</span>
              </button>

              <button
                onClick={() => setShowDrillholes(!showDrillholes)}
                className={`px-2.5 py-1 rounded border transition-colors flex items-center gap-1 cursor-pointer ${
                  showDrillholes
                    ? 'bg-[#eff4ff] border-[#4338ca] text-[#2a14b4] font-medium'
                    : 'bg-white border-[#c7c4d7] text-[#565e74]'
                }`}
              >
                <span className="w-2 h-2 rounded-full bg-red-600 inline-block"></span>
                <span>Drillholes</span>
              </button>
            </div>

            {/* Basemap & Zoom Tools */}
            <div className="flex items-center gap-1.5">
              <select
                value={basemap}
                onChange={(e) => setBasemap(e.target.value as 'shaded' | 'satellite')}
                className="bg-[#f8f9ff] border border-[#c7c4d7] rounded px-2 py-1 text-xs text-[#0b1c30] focus:outline-hidden cursor-pointer"
              >
                <option value="shaded">Geological Relief</option>
                <option value="satellite">Multispectral Satellite</option>
              </select>

              <div className="flex items-center border border-[#c7c4d7] rounded overflow-hidden">
                <button
                  onClick={() => setZoomLevel((z) => Math.min(z + 0.2, 1.8))}
                  className="p-1 hover:bg-[#eff4ff] text-[#565e74] hover:text-[#0b1c30] transition-colors"
                  title="Zoom In"
                >
                  <ZoomIn className="w-3.5 h-3.5" />
                </button>
                <button
                  onClick={() => setZoomLevel((z) => Math.max(z - 0.2, 0.8))}
                  className="p-1 hover:bg-[#eff4ff] text-[#565e74] hover:text-[#0b1c30] transition-colors border-l border-[#c7c4d7]"
                  title="Zoom Out"
                >
                  <ZoomOut className="w-3.5 h-3.5" />
                </button>
                <button
                  onClick={() => setZoomLevel(1)}
                  className="p-1 hover:bg-[#eff4ff] text-[#565e74] hover:text-[#0b1c30] transition-colors border-l border-[#c7c4d7]"
                  title="Reset Zoom"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          </div>

          {/* Geological Vector Map Canvas */}
          <div className="relative w-full h-[450px] bg-[#f8fafc] border border-[#c7c4d7] rounded-lg overflow-hidden flex items-center justify-center">
            <div
              className="w-full h-full transition-transform duration-300 ease-out origin-center"
              style={{ transform: `scale(${zoomLevel})` }}
            >
              <svg
                className="w-full h-full select-none"
                viewBox="0 0 800 450"
                xmlns="http://www.w3.org/2000/svg"
              >
                <defs>
                  {/* Grid */}
                  <pattern
                    id="gis-grid"
                    width="50"
                    height="50"
                    patternUnits="userSpaceOnUse"
                  >
                    <path
                      d="M 50 0 L 0 0 0 50"
                      fill="none"
                      stroke="#e2e8f0"
                      strokeWidth="0.8"
                      strokeDasharray="2,2"
                    />
                  </pattern>

                  {/* High Prospectivity Gradient */}
                  <radialGradient id="area-a-glow" cx="40%" cy="50%" r="50%">
                    <stop offset="0%" stopColor="#4338ca" stopOpacity="0.4" />
                    <stop offset="80%" stopColor="#4338ca" stopOpacity="0.15" />
                    <stop offset="100%" stopColor="#4338ca" stopOpacity="0.0" />
                  </radialGradient>

                  {/* Magnetics Anomaly Gradient */}
                  <radialGradient id="mag-heat" cx="50%" cy="50%" r="50%">
                    <stop offset="0%" stopColor="#dc2626" stopOpacity="0.3" />
                    <stop offset="40%" stopColor="#ea580c" stopOpacity="0.2" />
                    <stop offset="70%" stopColor="#eab308" stopOpacity="0.12" />
                    <stop offset="100%" stopColor="#3b82f6" stopOpacity="0.0" />
                  </radialGradient>
                </defs>

                {/* Basemap Relief / Background */}
                <rect width="100%" height="100%" fill={basemap === 'satellite' ? '#0f172a' : '#f8fafc'} />
                <rect width="100%" height="100%" fill="url(#gis-grid)" />

                {/* Lithological Strata Contours */}
                {showLithology && (
                  <g opacity={basemap === 'satellite' ? '0.45' : '0.85'}>
                    {/* Tirodi Gneiss Basement */}
                    <path
                      d="M 0,0 L 800,0 L 800,160 C 650,190 520,130 380,180 C 240,220 120,160 0,210 Z"
                      fill={basemap === 'satellite' ? '#1e293b' : '#eff6ff'}
                      stroke="#cbd5e1"
                      strokeWidth="1"
                    />
                    <text
                      x="40"
                      y="50"
                      fill="#64748b"
                      fontFamily="Inter"
                      fontSize="11"
                      fontWeight="600"
                      opacity="0.8"
                    >
                      TIRODI BIOTITE GNEISS (ARCHEAN BASEMENT)
                    </text>

                    {/* Mansar Formation (Manganese Ore Horizon) */}
                    <path
                      d="M 0,210 C 120,160 240,220 380,180 C 520,130 650,190 800,160 L 800,320 C 680,340 500,290 350,350 C 200,410 80,330 0,360 Z"
                      fill={basemap === 'satellite' ? '#334155' : '#e0e7ff'}
                      stroke="#818cf8"
                      strokeWidth="1.5"
                      strokeDasharray="4 2"
                    />
                    <text
                      x="40"
                      y="270"
                      fill="#4338ca"
                      fontFamily="Inter"
                      fontSize="11"
                      fontWeight="700"
                      opacity="0.9"
                    >
                      MANSAR FORMATION — PRIMARY MANGANIFEROUS HORIZON
                    </text>

                    {/* Bichua Formation (Dolomite & Calc-Silicate) */}
                    <path
                      d="M 0,360 C 80,330 200,410 350,350 C 500,290 680,340 800,320 L 800,450 L 0,450 Z"
                      fill={basemap === 'satellite' ? '#1e293b' : '#f1f5f9'}
                      stroke="#cbd5e1"
                      strokeWidth="1"
                    />
                    <text
                      x="40"
                      y="420"
                      fill="#64748b"
                      fontFamily="Inter"
                      fontSize="11"
                      fontWeight="600"
                      opacity="0.8"
                    >
                      BICHUA FORMATION (CALC-SILICATE & MARBLE)
                    </text>
                  </g>
                )}

                {/* Magnetic Susceptibility Heatmap */}
                {showMagnetics && (
                  <g>
                    <ellipse cx="230" cy="280" rx="180" ry="110" fill="url(#mag-heat)" />
                    <ellipse cx="480" cy="140" rx="130" ry="80" fill="url(#mag-heat)" opacity="0.6" />
                  </g>
                )}

                {/* Gravity Gradient Anomaly */}
                {showGravity && (
                  <g stroke="#0284c7" strokeWidth="1.5" strokeDasharray="3 3" fill="none" opacity="0.65">
                    <circle cx="230" cy="270" r="90" />
                    <circle cx="230" cy="270" r="140" />
                    <circle cx="500" cy="150" r="70" />
                  </g>
                )}

                {/* Regional Shear Fault Lineaments */}
                <g stroke="#ba1a1a" strokeWidth="2" strokeDasharray="6,4" opacity="0.8">
                  <path d="M 40,360 L 350,220 L 620,130 L 780,90" />
                  <path d="M 160,420 L 420,290 L 590,260" stroke="#f97316" strokeWidth="1.5" strokeDasharray="4,4" />
                </g>

                {/* INTERACTIVE PROSPECTIVITY POLYGONS */}
                {/* Area A: Priority 1 High (SW Shear) */}
                <g
                  onClick={() => setSelectedAreaId('area-a')}
                  className="cursor-pointer group"
                >
                  <polygon
                    points="120,220 280,200 320,330 180,360 100,300"
                    fill={selectedAreaId === 'area-a' ? '#4338ca' : '#6366f1'}
                    fillOpacity={selectedAreaId === 'area-a' ? '0.35' : '0.2'}
                    stroke="#2a14b4"
                    strokeWidth={selectedAreaId === 'area-a' ? '3' : '1.5'}
                  />
                  {/* Pulse Ring at Core Target */}
                  <circle cx="210" cy="275" r="18" fill="none" stroke="#2a14b4" strokeWidth="2" className="pulsing-target" />
                  <circle cx="210" cy="275" r="6" fill="#2a14b4" />
                  <text
                    x="225"
                    y="272"
                    fill="#2a14b4"
                    fontFamily="Inter"
                    fontSize="13"
                    fontWeight="800"
                  >
                    Area A (0.82)
                  </text>
                  <text
                    x="225"
                    y="288"
                    fill="#4338ca"
                    fontFamily="JetBrains Mono"
                    fontSize="10"
                    fontWeight="600"
                  >
                    Priority 1 • High Potential
                  </text>
                </g>

                {/* Area B: Priority 2 Medium (Tirodi Contact) */}
                <g
                  onClick={() => setSelectedAreaId('area-b')}
                  className="cursor-pointer group"
                >
                  <polygon
                    points="420,90 560,70 600,180 480,210 390,150"
                    fill={selectedAreaId === 'area-b' ? '#0284c7' : '#38bdf8'}
                    fillOpacity={selectedAreaId === 'area-b' ? '0.35' : '0.2'}
                    stroke="#0284c7"
                    strokeWidth={selectedAreaId === 'area-b' ? '3' : '1.5'}
                  />
                  <circle cx="490" cy="140" r="5" fill="#0284c7" />
                  <text
                    x="505"
                    y="138"
                    fill="#0369a1"
                    fontFamily="Inter"
                    fontSize="12"
                    fontWeight="700"
                  >
                    Area B (0.58)
                  </text>
                  <text
                    x="505"
                    y="152"
                    fill="#0284c7"
                    fontFamily="JetBrains Mono"
                    fontSize="10"
                    fontWeight="500"
                  >
                    Priority 2 • Med Potential
                  </text>
                </g>

                {/* Area C: Priority 3 Low (Eastern Siltstone Boundary) */}
                <g
                  onClick={() => setSelectedAreaId('area-c')}
                  className="cursor-pointer group"
                >
                  <polygon
                    points="620,230 750,200 780,320 680,370 600,300"
                    fill={selectedAreaId === 'area-c' ? '#475569' : '#94a3b8'}
                    fillOpacity={selectedAreaId === 'area-c' ? '0.35' : '0.2'}
                    stroke="#475569"
                    strokeWidth={selectedAreaId === 'area-c' ? '3' : '1.5'}
                  />
                  <circle cx="685" cy="285" r="5" fill="#475569" />
                  <text
                    x="700"
                    y="282"
                    fill="#1e293b"
                    fontFamily="Inter"
                    fontSize="12"
                    fontWeight="700"
                  >
                    Area C (0.31)
                  </text>
                  <text
                    x="700"
                    y="296"
                    fill="#64748b"
                    fontFamily="JetBrains Mono"
                    fontSize="10"
                    fontWeight="500"
                  >
                    Priority 3 • Baseline
                  </text>
                </g>

                {/* HISTORICAL DRILLHOLES */}
                {showDrillholes && (
                  <g>
                    {/* DH-101 */}
                    <g
                      onMouseEnter={() => setHoveredBorehole('DH-101: 41.2% Mn @ 84m (Intercept 6.2m)')}
                      onMouseLeave={() => setHoveredBorehole(null)}
                      className="cursor-pointer"
                    >
                      <circle cx="160" cy="250" r="4.5" fill="#dc2626" stroke="#ffffff" strokeWidth="1.5" />
                      <text x="170" y="246" fill="#7f1d1d" fontFamily="JetBrains Mono" fontSize="9" fontWeight="600">
                        DH-101
                      </text>
                    </g>

                    {/* DH-102 */}
                    <g
                      onMouseEnter={() => setHoveredBorehole('DH-102: 38.5% Mn @ 110m (Intercept 4.8m)')}
                      onMouseLeave={() => setHoveredBorehole(null)}
                      className="cursor-pointer"
                    >
                      <circle cx="250" cy="300" r="4.5" fill="#dc2626" stroke="#ffffff" strokeWidth="1.5" />
                      <text x="260" y="296" fill="#7f1d1d" fontFamily="JetBrains Mono" fontSize="9" fontWeight="600">
                        DH-102
                      </text>
                    </g>

                    {/* DH-103 Apex Target */}
                    <g
                      onMouseEnter={() => setHoveredBorehole('DH-103 (APEX): 45.6% High-Grade Mn @ 92m (Intercept 9.4m)')}
                      onMouseLeave={() => setHoveredBorehole(null)}
                      className="cursor-pointer"
                    >
                      <circle cx="210" cy="275" r="5.5" fill="#b91c1c" stroke="#fef08a" strokeWidth="2" />
                      <text x="175" y="305" fill="#991b1b" fontFamily="JetBrains Mono" fontSize="9" fontWeight="700">
                        DH-103 ★
                      </text>
                    </g>

                    {/* DH-104 in Area B */}
                    <g
                      onMouseEnter={() => setHoveredBorehole('DH-104: 34.2% Mn @ 132m (Intercept 3.1m)')}
                      onMouseLeave={() => setHoveredBorehole(null)}
                      className="cursor-pointer"
                    >
                      <circle cx="460" cy="120" r="4" fill="#dc2626" stroke="#ffffff" strokeWidth="1.5" />
                      <text x="470" y="116" fill="#7f1d1d" fontFamily="JetBrains Mono" fontSize="9" fontWeight="600">
                        DH-104
                      </text>
                    </g>

                    {/* DH-105 in Area B */}
                    <g
                      onMouseEnter={() => setHoveredBorehole('DH-105: 36.8% Mn @ 145m (Intercept 4.0m)')}
                      onMouseLeave={() => setHoveredBorehole(null)}
                      className="cursor-pointer"
                    >
                      <circle cx="530" cy="165" r="4" fill="#dc2626" stroke="#ffffff" strokeWidth="1.5" />
                      <text x="540" y="161" fill="#7f1d1d" fontFamily="JetBrains Mono" fontSize="9" fontWeight="600">
                        DH-105
                      </text>
                    </g>
                  </g>
                )}
              </svg>
            </div>

            {/* Hover Tooltip for Boreholes */}
            {hoveredBorehole && (
              <div className="absolute top-3 left-1/2 -translate-x-1/2 bg-[#0b1c30] text-white text-xs px-3 py-1.5 rounded shadow-lg border border-slate-700 pointer-events-none z-10 font-mono">
                {hoveredBorehole}
              </div>
            )}

            {/* North Indicator */}
            <div className="absolute top-3 right-3 bg-white/95 border border-[#c7c4d7] px-2.5 py-1.5 rounded-lg text-center shadow-xs">
              <span className="text-[10px] font-mono font-bold block text-[#0b1c30]">
                NORTH
              </span>
              <Compass className="w-4 h-4 text-[#2a14b4] mx-auto mt-0.5 animate-spin-slow" />
            </div>

            {/* Metric scale bar & coordinates */}
            <div className="absolute bottom-3 left-3 bg-white/95 border border-[#c7c4d7] px-3 py-1.5 rounded-lg text-[11px] font-mono text-[#464554] shadow-xs flex items-center gap-4">
              <div className="flex items-center gap-2">
                <span>0</span>
                <div className="w-16 h-1.5 bg-[#0b1c30] flex">
                  <div className="w-8 h-full bg-slate-400"></div>
                </div>
                <span>500m</span>
                <span className="text-[#2a14b4] font-semibold">1 km</span>
              </div>
              <span className="border-l border-[#c7c4d7] pl-3">
                Grid: WGS 84 / UTM Zone 44N
              </span>
            </div>
          </div>

          {/* Area Selector Quick Strip */}
          <div className="grid grid-cols-3 gap-2 pt-1 text-xs">
            {PROSPECTIVITY_AREAS.map((area) => (
              <button
                key={area.id}
                onClick={() => setSelectedAreaId(area.id)}
                className={`p-2 rounded-lg border text-left transition-all cursor-pointer ${
                  selectedAreaId === area.id
                    ? 'border-[#2a14b4] bg-[#eff4ff] ring-1 ring-[#2a14b4]'
                    : 'border-[#c7c4d7] bg-white hover:bg-[#f8f9ff]'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-[#0b1c30]">{area.name}</span>
                  <span className="font-mono text-[11px] font-bold text-[#2a14b4]">
                    {Math.round(area.index * 100)}/100
                  </span>
                </div>
                <div className="text-[11px] text-[#565e74] truncate mt-0.5">
                  {area.location}
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Right Column: Prospectivity Inspector & Evidence Fusion (4 cols) */}
        <div className="lg:col-span-4 bg-white border border-[#c7c4d7] rounded-xl p-4 shadow-xs flex flex-col space-y-4">
          {/* Selected Area Title & Priority Header */}
          <div className="pb-3 border-b border-[#c7c4d7]/60">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <h2 className="text-lg font-bold text-[#0b1c30]">
                  {selectedArea.name} ({selectedArea.code})
                </h2>
                {reviewedAreas[selectedArea.id] && (
                  <span className="bg-emerald-100 text-emerald-800 text-[10px] font-semibold px-1.5 py-0.5 rounded flex items-center gap-0.5 border border-emerald-300">
                    <CheckCircle className="w-3 h-3" /> Reviewed
                  </span>
                )}
              </div>
              <span className={`text-xs font-semibold px-2 py-0.5 rounded ${selectedArea.priorityColor}`}>
                {selectedArea.priority}
              </span>
            </div>
            <div className="text-xs text-[#565e74] mt-1 flex items-center gap-2">
              <span className="font-mono">{selectedArea.coordinates}</span>
              <span>•</span>
              <span>{selectedArea.areaKm2} km²</span>
            </div>
          </div>

          {/* Index & Confidence Card */}
          <div className="p-3 rounded-lg bg-[#eff4ff] border border-[#c7c4d7]/70 flex items-center justify-between">
            <div>
              <span className="text-xs text-[#565e74] block">Prospectivity Index</span>
              <span className="font-mono text-2xl font-black text-[#2a14b4]">
                {Math.round(selectedArea.index * 100)}/100
              </span>
              <span className="text-xs text-[#565e74] block mt-0.5">Scale: 0.00 – 1.00</span>
            </div>
            <div className="text-right">
              <span className="inline-block px-2 py-1 bg-white text-[#005137] border border-emerald-300 rounded text-xs font-bold font-mono">
                {selectedArea.confidence}
              </span>
              <span className="text-[11px] text-[#565e74] block mt-1">
                IBM UNFC Class G2/G1
              </span>
            </div>
          </div>

          {/* Geological Description & Depth */}
          <div className="space-y-2 text-xs">
            <div>
              <span className="font-semibold text-[#0b1c30] block mb-0.5">
                Target Geological Horizon:
              </span>
              <p className="text-[#464554] leading-relaxed">
                {selectedArea.description}
              </p>
            </div>
            <div className="p-2 rounded bg-[#f8f9ff] border border-[#c7c4d7]/60">
              <span className="font-semibold text-[#0b1c30] block">Estimated Ore Depth Window:</span>
              <span className="font-mono text-[#2a14b4] font-medium">
                {selectedArea.depthEstimate}
              </span>
            </div>
          </div>

          {/* Multi-Criteria Evidence Fusion Breakdown */}
          <div className="space-y-2 pt-2 border-t border-[#c7c4d7]/60">
            <h3 className="text-xs font-semibold text-[#0b1c30] flex items-center justify-between">
              <span>Evidence Fusion Attribution</span>
              <span className="text-[#565e74] font-normal">Weights Normalized</span>
            </h3>

            <div className="space-y-2 text-xs">
              {/* Factor 1: Structural Lineaments */}
              <div>
                <div className="flex justify-between text-[#0b1c30] font-medium mb-1">
                  <span>Structural Lineaments & Shear</span>
                  <span className="font-mono font-bold text-[#4338ca]">
                    {(selectedArea.evidence.structuralLineaments * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-[#4338ca] rounded-full transition-all duration-500"
                    style={{
                      width: `${selectedArea.evidence.structuralLineaments * 100}%`,
                    }}
                  ></div>
                </div>
              </div>

              {/* Factor 2: Magnetic High Anomaly */}
              <div>
                <div className="flex justify-between text-[#0b1c30] font-medium mb-1">
                  <span>Magnetic High Anomaly (RTP)</span>
                  <span className="font-mono font-bold text-[#0284c7]">
                    {(selectedArea.evidence.magneticHighAnomaly * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-[#0284c7] rounded-full transition-all duration-500"
                    style={{
                      width: `${selectedArea.evidence.magneticHighAnomaly * 100}%`,
                    }}
                  ></div>
                </div>
              </div>

              {/* Factor 3: Geochemical Assays */}
              <div>
                <div className="flex justify-between text-[#0b1c30] font-medium mb-1">
                  <span>Surface Geochem Assays (&gt;35% Mn)</span>
                  <span className="font-mono font-bold text-[#005137]">
                    {(selectedArea.evidence.geochemicalAssays * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-emerald-600 rounded-full transition-all duration-500"
                    style={{
                      width: `${selectedArea.evidence.geochemicalAssays * 100}%`,
                    }}
                  ></div>
                </div>
              </div>

              {/* Factor 4: Historical Core Proximity */}
              <div>
                <div className="flex justify-between text-[#0b1c30] font-medium mb-1">
                  <span>Historical Core & Borehole Intercepts</span>
                  <span className="font-mono font-bold text-[#565e74]">
                    {(selectedArea.evidence.historicalCoreProximity * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-slate-500 rounded-full transition-all duration-500"
                    style={{
                      width: `${selectedArea.evidence.historicalCoreProximity * 100}%`,
                    }}
                  ></div>
                </div>
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="pt-3 border-t border-[#c7c4d7]/60 space-y-2">
            <button
              onClick={() => handleMarkReview(selectedArea.id)}
              className={`w-full py-2 px-3 text-xs font-semibold rounded flex items-center justify-center gap-2 transition-all cursor-pointer ${
                reviewedAreas[selectedArea.id]
                  ? 'bg-emerald-50 text-emerald-800 border border-emerald-300 hover:bg-emerald-100'
                  : 'bg-[#4338ca] text-white hover:bg-[#2a14b4]'
              }`}
            >
              <CheckCircle className="w-3.5 h-3.5" />
              <span>
                {reviewedAreas[selectedArea.id]
                  ? 'Review Approved (Click to Toggle)'
                  : 'Mark for Expert Geological Review'}
              </span>
            </button>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              <button
                onClick={handleExportGeoCSV}
                type="button"
                aria-label="Export selected geographic area as CSV"
                className="py-1.5 px-2 bg-white border border-[#c7c4d7] hover:bg-[#eff4ff] text-xs text-[#0b1c30] font-medium rounded flex items-center justify-center gap-1.5 transition-colors cursor-pointer"
              >
                <Download className="w-3.5 h-3.5 text-[#565e74]" />
                <span>Geo CSV</span>
              </button>

              <button
                onClick={handleExportGeoExcel}
                type="button"
                aria-label="Export selected geographic area for Excel"
                className="py-1.5 px-2 bg-white border border-[#c7c4d7] hover:bg-[#eff4ff] text-xs text-[#0b1c30] font-medium rounded flex items-center justify-center gap-1.5 transition-colors cursor-pointer"
              >
                <Download className="w-3.5 h-3.5 text-[#565e74]" />
                <span>Geo Excel</span>
              </button>

              <button
                onClick={() => onOpenDrillPlanModal(selectedArea)}
                type="button"
                className="py-1.5 px-2 bg-white border border-[#c7c4d7] hover:bg-[#eff4ff] text-xs text-[#0b1c30] font-medium rounded flex items-center justify-center gap-1.5 transition-colors cursor-pointer"
              >
                <FileText className="w-3.5 h-3.5 text-[#2a14b4]" />
                <span>View Drill Plan</span>
              </button>
            </div>
          </div>

          {/* MT4 357-Cell Synthetic Grid Inspector */}
          {prospectivityResults.length > 0 && (
            <div className="p-3 bg-[#f8f9ff] border border-[#c7c4d7] rounded-xl space-y-2 text-xs">
              <div className="flex items-center justify-between pb-1.5 border-b border-[#c7c4d7]/60">
                <span className="font-bold text-[#0b1c30]">MT4 Spatial Grid Predictions</span>
                <span className="text-[10px] font-mono bg-blue-100 text-blue-800 px-1.5 py-0.5 rounded">
                  {prospectivityResults.length} Cells
                </span>
              </div>
              <div className="max-h-40 overflow-y-auto space-y-1 pr-1">
                {prospectivityResults.slice(0, 15).map((cell) => (
                  <div
                    key={cell.record_id}
                    onClick={() => setSelectedCell(cell)}
                    className={`p-1.5 rounded cursor-pointer flex items-center justify-between transition-colors ${
                      selectedCell?.record_id === cell.record_id
                        ? 'bg-[#eff4ff] border border-[#2a14b4]/40 font-semibold'
                        : 'hover:bg-slate-100 border border-transparent'
                    }`}
                  >
                    <span className="font-mono text-[11px]">{cell.record_id}</span>
                    <span className="text-[10px] text-[#565e74]">
                      {cell.latitude.toFixed(4)}, {cell.longitude.toFixed(4)}
                    </span>
                    <span
                      className={`text-[10px] font-mono px-1.5 py-0.5 rounded ${
                        cell.prospectivity_class === 'HIGH'
                          ? 'bg-emerald-100 text-emerald-800'
                          : cell.prospectivity_class === 'MEDIUM'
                          ? 'bg-amber-100 text-amber-800'
                          : 'bg-slate-100 text-slate-700'
                      }`}
                    >
                      {cell.prospectivity_score}% ({cell.prospectivity_class})
                    </span>
                  </div>
                ))}
              </div>
              <div className="text-[10px] text-[#565e74] pt-1 text-center italic">
                Showing top cells • All 357 validated against ProspectivityResult
              </div>
            </div>
          )}
        </div>
      </div>


      {/* Statutory Disclaimer Notice */}
      <div className="p-3 bg-amber-50/80 border border-amber-200 rounded-xl text-xs text-amber-900 flex items-start gap-2.5 shadow-xs">
        <Info className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold">Statutory Exploration Protocol Notice:</span>{' '}
          Prospectivity indices are computer-modeled probabilistic boundaries synthesized from geophysical and remote-sensing proxies. Physical diamond core drilling (minimum 50m spacing) and NABL-accredited assay verification are mandatory before reserve categorization under Indian Bureau of Mines (IBM) UNFC norms.
        </div>
      </div>
    </div>
  );
};
