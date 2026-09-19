import React, { useEffect, useMemo, useState } from 'react';
import { CircleMarker, MapContainer, Popup, ScaleControl, TileLayer, useMap, useMapEvents } from 'react-leaflet';
import type { LatLngBoundsExpression, LeafletMouseEvent } from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { Compass, Expand, Layers, Map as MapIcon, Maximize2, RotateCcw } from 'lucide-react';
import { PROSPECTIVITY_AREAS } from '../data/mockData';
import { ProspectivityResult } from '../types';
import { loadProspectivity } from '../services/dashboardApi';

type MapMode = 'loading' | 'ready' | 'fallback';
type LayerId = 'prospectivity' | 'lithology' | 'faults' | 'magnetic' | 'drillholes';
type BaseLayer = 'satellite' | 'openstreetmap' | 'terrain';

interface ExplorationMapProps {
  compact?: boolean;
  onExpand?: () => void;
}

interface SelectedCell {
  id: string;
  score: string;
  source: string;
  modelStatus: string;
  evidence: string;
  position: [number, number];
}

const DEMO_CENTER: [number, number] = [21.901, 80.21];
const DEMO_POINTS = [
  { id: 'Area A', position: [21.902, 80.205] as [number, number], score: '0.82', evidence: 'Provisional GIS fixture' },
  { id: 'Area B', position: [21.906, 80.218] as [number, number], score: '0.58', evidence: 'Provisional GIS fixture' },
  { id: 'Area C', position: [21.894, 80.226] as [number, number], score: '0.31', evidence: 'Provisional GIS fixture' },
];

const SATELLITE_URL = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}';
const OSM_URL = 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png';
const TERRAIN_URL = 'https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png';
const SATELLITE_ATTRIBUTION = 'Tiles © Esri — Source: Esri, Maxar, Earthstar Geographics, and the GIS User Community';
const OSM_ATTRIBUTION = '© OpenStreetMap contributors';
const TERRAIN_ATTRIBUTION = 'Map data © OpenStreetMap contributors, SRTM | Map style © OpenTopoMap';

function toSelectedCell(cell: ProspectivityResult): SelectedCell {
  return {
    id: cell.record_id,
    score: `${cell.prospectivity_score}/100 (${cell.prospectivity_class})`,
    source: 'LIVE API',
    modelStatus: `Model version: ${cell.model_version}; training readiness not established`,
    evidence: 'Only contract fields returned; no additional evidence supplied',
    position: [cell.latitude, cell.longitude],
  };
}

function StaticFallbackMap({ onSelect }: { onSelect: (cell: SelectedCell) => void }) {
  return (
    <div className="relative h-full min-h-[280px] overflow-hidden rounded-lg border border-amber-300 bg-[#f8fafc]">
      <svg className="h-full w-full" viewBox="0 0 800 420" role="img" aria-label="Demonstration provisional static map fallback">
        <defs><pattern id="mnsight-map-grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M 40 0 L 0 0 0 40" fill="none" stroke="#cbd5e1" strokeDasharray="2 2" /></pattern></defs>
        <rect width="800" height="420" fill="url(#mnsight-map-grid)" />
        <path d="M0 300 C150 220 210 330 360 240 S620 180 800 90 L800 420 L0 420 Z" fill="#dbeafe" opacity=".65" />
        <path d="M40 380 L240 150 L480 190 L750 55" fill="none" stroke="#64748b" strokeWidth="4" strokeDasharray="10 8" />
        {DEMO_POINTS.map((point, index) => {
          const x = [190, 420, 650][index];
          const y = [270, 170, 250][index];
          return <g key={point.id} onClick={() => onSelect({ id: point.id, score: point.score, source: 'DEMONSTRATION / PROVISIONAL', modelStatus: 'Prospectivity training blocked; verified ground truth pending', evidence: point.evidence, position: point.position })} className="cursor-pointer"><circle cx={x} cy={y} r="34" fill="#4338ca" fillOpacity=".18" stroke="#4338ca" strokeWidth="2" /><circle cx={x} cy={y} r="5" fill="#4338ca" /><text x={x + 12} y={y - 4} fill="#1e1b4b" fontSize="14" fontWeight="700">{point.id}</text><text x={x + 12} y={y + 14} fill="#334155" fontSize="11">DEMO / PROVISIONAL</text></g>;
        })}
      </svg>
      <div className="absolute left-3 top-3 rounded border border-amber-300 bg-amber-100 px-2 py-1 text-[10px] font-bold text-amber-900">DEMONSTRATION / PROVISIONAL</div>
      <div className="absolute bottom-3 left-3 rounded border border-[#c7c4d7] bg-white/95 px-2 py-1 text-[10px] text-[#565e74]">Online map tiles unavailable; static fallback shown</div>
    </div>
  );
}

function MapViewport({ points }: { points: [number, number][] }) {
  const map = useMap();
  useEffect(() => {
    if (points.length > 1) map.fitBounds(points as LatLngBoundsExpression, { padding: [24, 24] });
    else if (points.length === 1) map.setView(points[0], map.getZoom());
  }, [map, points]);
  return null;
}

function CoordinateReadout({ onMove }: { onMove: (position: [number, number]) => void }) {
  useMapEvents({ mousemove: (event: LeafletMouseEvent) => onMove([event.latlng.lat, event.latlng.lng]) });
  return null;
}

function FullscreenButton() {
  const map = useMap();
  return <button type="button" onClick={() => { const container = map.getContainer(); if (document.fullscreenElement) void document.exitFullscreen(); else void container.requestFullscreen?.(); }} className="leaflet-control-button" aria-label="Toggle fullscreen map"><Maximize2 className="h-3.5 w-3.5" /></button>;
}

function BaseTiles({ baseLayer, onTileError }: { baseLayer: BaseLayer; onTileError: () => void }) {
  if (baseLayer === 'openstreetmap') return <TileLayer url={OSM_URL} attribution={OSM_ATTRIBUTION} eventHandlers={{ tileerror: onTileError }} />;
  if (baseLayer === 'terrain') return <TileLayer url={TERRAIN_URL} attribution={TERRAIN_ATTRIBUTION} eventHandlers={{ tileerror: onTileError }} />;
  return <TileLayer url={SATELLITE_URL} attribution={SATELLITE_ATTRIBUTION} eventHandlers={{ tileerror: onTileError }} />;
}

const layerLabels: Record<LayerId, string> = {
  prospectivity: 'Prospectivity grid cells',
  lithology: 'Lithology',
  faults: 'Geological faults',
  magnetic: 'Magnetic anomalies',
  drillholes: 'Drillholes / boreholes',
};

export const ExplorationMap: React.FC<ExplorationMapProps> = ({ compact = false, onExpand }) => {
  const [mapMode, setMapMode] = useState<MapMode>('loading');
  const [prospectivityMode, setProspectivityMode] = useState<'live' | 'demo'>('demo');
  const [cells, setCells] = useState<ProspectivityResult[]>([]);
  const [baseLayer, setBaseLayer] = useState<BaseLayer>('satellite');
  const [opacity, setOpacity] = useState(45);
  const [coordinate, setCoordinate] = useState<[number, number]>(DEMO_CENTER);
  const [selectedCell, setSelectedCell] = useState<SelectedCell | null>(null);
  const [mapError, setMapError] = useState<string | null>(null);
  const [enabledLayers, setEnabledLayers] = useState<Record<LayerId, boolean>>({ prospectivity: true, lithology: false, faults: false, magnetic: false, drillholes: false });

  useEffect(() => {
    let active = true;
    void loadProspectivity().then((result) => {
      if (active) {
        setCells(result.cells);
        setProspectivityMode(result.mode);
      }
    });
    return () => { active = false; };
  }, []);

  const liveCells = useMemo(() => cells.filter((cell) => Number.isFinite(cell.latitude) && Number.isFinite(cell.longitude)), [cells]);
  const livePositions = useMemo(() => liveCells.map((cell) => [cell.latitude, cell.longitude] as [number, number]), [liveCells]);
  const displayPoints = liveCells.length ? liveCells : DEMO_POINTS;
  const fallbackCount = PROSPECTIVITY_AREAS.length;
  const displayMode = mapMode === 'fallback' ? 'demo' : prospectivityMode;
  const statusNotice = displayMode === 'live'
    ? 'LIVE API — Model readiness: prospectivity training blocked; verified ground truth pending (P=0, N=0 verified in-grid).'
    : 'DEMONSTRATION FALLBACK — Prospectivity training blocked; verified ground truth pending (P=0, N=0 verified in-grid).';

  const handleTileError = () => {
    setMapError('Online map tiles failed to load.');
    setMapMode('fallback');
  };
  const handleMapReady = () => setMapMode('ready');
  const toggleLayer = (layer: LayerId) => {
    if (layer !== 'prospectivity') return;
    setEnabledLayers((current) => ({ ...current, prospectivity: !current.prospectivity }));
  };

  const mapBody = mapMode === 'fallback' ? (
    <StaticFallbackMap onSelect={setSelectedCell} />
  ) : (
    <MapContainer center={DEMO_CENTER} zoom={compact ? 11 : 13} scrollWheelZoom zoomControl className="h-full min-h-[280px] w-full rounded-lg border border-[#c7c4d7]" whenReady={handleMapReady}>
      <BaseTiles baseLayer={baseLayer} onTileError={handleTileError} />
      <ScaleControl position="bottomleft" />
      <MapViewport points={livePositions} />
      <CoordinateReadout onMove={setCoordinate} />
      {enabledLayers.prospectivity && displayPoints.map((point) => {
        const live = 'record_id' in point;
        const selected = live ? toSelectedCell(point) : { id: point.id, score: point.score, source: 'DEMONSTRATION / PROVISIONAL', modelStatus: 'Prospectivity training blocked; verified ground truth pending', evidence: point.evidence, position: point.position };
        return <CircleMarker key={selected.id} center={selected.position} radius={live ? 7 : 12} pathOptions={{ color: '#4338ca', fillColor: '#6366f1', fillOpacity: opacity / 100, weight: 2 }} eventHandlers={{ click: () => setSelectedCell(selected) }}><Popup><strong>{selected.id}</strong><br />Score: {selected.score}<br />Source: {selected.source}<br />Model status: {selected.modelStatus}<br />Evidence: {selected.evidence}</Popup></CircleMarker>;
      })}
      <FullscreenButton />
    </MapContainer>
  );

  return (
    <div className="relative flex min-h-[280px] flex-col gap-2">
      <div onClick={() => compact && onExpand?.()} className="relative min-h-[280px] flex-1" aria-label={compact ? 'Open full interactive exploration map' : undefined}>
        {mapBody}
      </div>
      {mapMode === 'loading' && <div className="absolute inset-0 flex items-center justify-center rounded-lg bg-white/80 text-xs text-[#565e74]">Loading interactive GIS map…</div>}
      {mapMode === 'fallback' && <div className="rounded border border-amber-300 bg-amber-50 px-2 py-1 text-[11px] text-amber-900">{mapError ?? 'Interactive map unavailable; showing the static demonstration map.'}</div>}
      <div className="rounded border border-[#c7c4d7] bg-white p-2 text-xs">
        <div className="flex flex-wrap items-center gap-2">
          <span className="flex items-center gap-1 font-semibold text-[#0b1c30]"><Layers className="h-3.5 w-3.5" /> Layers</span>
          {(Object.keys(layerLabels) as LayerId[]).map((layer) => <label key={layer} className="flex items-center gap-1 text-[11px] text-[#334155]"><input type="checkbox" checked={enabledLayers[layer]} disabled={layer !== 'prospectivity'} onChange={() => toggleLayer(layer)} /><span>{layerLabels[layer]}</span>{layer !== 'prospectivity' && <span className="text-[10px] text-[#64748b]">{layer === 'magnetic' ? 'Magnetic data unavailable' : 'Data unavailable'}</span>}</label>)}
          <label className="ml-auto flex items-center gap-1 text-[11px] text-[#334155]">Base map <select value={baseLayer} onChange={(event) => setBaseLayer(event.target.value as BaseLayer)} className="rounded border border-[#c7c4d7] px-1 py-0.5"><option value="satellite">Satellite imagery</option><option value="openstreetmap">OpenStreetMap</option><option value="terrain">Terrain (OpenTopoMap)</option></select></label>
          <label className="flex items-center gap-1 text-[11px] text-[#334155]">Opacity <input type="range" min="10" max="90" value={opacity} onChange={(event) => setOpacity(Number(event.target.value))} /></label>
          {onExpand && <button type="button" onClick={onExpand} className="inline-flex items-center gap-1 rounded bg-[#4338ca] px-2 py-1 text-[11px] font-semibold text-white"><Expand className="h-3.5 w-3.5" /> Expand</button>}
        </div>
        <div className="mt-2 flex flex-wrap items-center gap-3 text-[10px] text-[#565e74]"><span><MapIcon className="mr-1 inline h-3 w-3" />{displayMode === 'live' ? `LIVE API — ${liveCells.length} returned cells` : `DEMONSTRATION / PROVISIONAL — ${fallbackCount} fixture cells`}</span><span><Compass className="mr-1 inline h-3 w-3" />Coordinates: {coordinate[0].toFixed(5)}, {coordinate[1].toFixed(5)}</span><span><RotateCcw className="mr-1 inline h-3 w-3" />Satellite imagery is base context only; it does not detect manganese reserves.</span></div>
      </div>
      {displayMode === 'demo' && <div className="text-[10px] text-amber-900">{statusNotice} Demo overlay labels are provisional and are not validated GIS or discoveries.</div>}
      {displayMode === 'live' && <div className="text-[10px] text-emerald-800">{statusNotice} Live API cells are shown only after contract validation.</div>}
      {selectedCell && <aside className="absolute right-2 top-2 z-10 w-64 rounded-lg border border-[#c7c4d7] bg-white/95 p-3 text-xs shadow-lg"><div className="flex items-center justify-between"><strong className="text-[#0b1c30]">Cell information</strong><button type="button" onClick={() => setSelectedCell(null)} aria-label="Close cell information">×</button></div><dl className="mt-2 space-y-1 text-[#334155]"><div><dt className="inline font-semibold">Cell ID:</dt> <dd className="inline">{selectedCell.id}</dd></div><div><dt className="inline font-semibold">Score:</dt> <dd className="inline">{selectedCell.score}</dd></div><div><dt className="inline font-semibold">Source:</dt> <dd className="inline">{selectedCell.source}</dd></div><div><dt className="inline font-semibold">Model status:</dt> <dd className="inline">{selectedCell.modelStatus}</dd></div><div><dt className="inline font-semibold">Evidence:</dt> <dd className="inline">{selectedCell.evidence}</dd></div></dl></aside>}
    </div>
  );
};
