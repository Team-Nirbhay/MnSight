import { ProspectivityResult } from '../types';

export interface ProspectivityGeoJsonFeature {
  type: 'Feature';
  geometry: {
    type: 'Point';
    coordinates: [number, number];
  };
  properties: Omit<ProspectivityResult, 'latitude' | 'longitude'>;
}

export function isProspectivityResult(value: unknown): value is ProspectivityResult {
  if (typeof value !== 'object' || value === null) return false;
  const record = value as Record<string, unknown>;
  return (
    typeof record.record_id === 'string' &&
    typeof record.latitude === 'number' &&
    record.latitude >= -90 && record.latitude <= 90 &&
    typeof record.longitude === 'number' &&
    record.longitude >= -180 && record.longitude <= 180 &&
    typeof record.prospectivity_score === 'number' &&
    record.prospectivity_score >= 0 && record.prospectivity_score <= 100 &&
    (record.prospectivity_class === 'LOW' || record.prospectivity_class === 'MEDIUM' || record.prospectivity_class === 'HIGH') &&
    typeof record.model_version === 'string' &&
    (typeof record.schema_version === 'number' || typeof record.schema_version === 'string') &&
    (typeof record.timestamp === 'string' || typeof record.timestamp === 'undefined' || record.timestamp === null)
  );
}


export function prospectivityToGeoJson(record: ProspectivityResult): ProspectivityGeoJsonFeature {
  const { latitude, longitude, ...properties } = record;
  return {
    type: 'Feature',
    geometry: { type: 'Point', coordinates: [longitude, latitude] },
    properties,
  };
}
