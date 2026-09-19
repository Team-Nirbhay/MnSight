import { ApiErrorResponse, ProductionForecastResult, ShortfallResult, ProspectivityApiResponse, ProspectivityResult } from '../types';
import { isProspectivityResult } from '../utils/prospectivity';
import { FALLBACK_PROSPECTIVITY, FALLBACK_FORECAST, FALLBACK_SHORTFALL } from '../data/contractFallback';

export type ConnectionMode = 'loading' | 'live' | 'demo';

export interface DashboardConnectionState {
  mode: ConnectionMode;
  message: string;
}

const apiBaseUrl = (import.meta.env?.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, '');

export interface DashboardDataResult<T> {
  data: T;
  mode: 'live' | 'demo';
  message: string;
}

export interface ProspectivityDataResult {
  data: ProspectivityApiResponse;
  cells: ProspectivityResult[];
  mode: 'live' | 'demo';
  message: string;
}

export class DashboardApiError extends Error {
  constructor(public readonly status: number, public readonly details: ApiErrorResponse) {
    super(details.message);
  }
}

type Fetcher = typeof fetch;

async function requestOrFallback<T>(
  path: string,
  fallback: T,
  baseUrl = apiBaseUrl,
  fetcher: Fetcher = fetch,
): Promise<DashboardDataResult<T>> {
  if (!baseUrl) {
    return {
      data: fallback,
      mode: 'demo',
      message: 'No API base URL configured; showing contract-compatible demo data only. Not authoritative.',
    };
  }

  try {
    const response = await fetcher(`${baseUrl}${path}`);
    const payload = await response.json();
    if (!response.ok) throw new DashboardApiError(response.status, payload as ApiErrorResponse);
    return { data: payload as T, mode: 'live', message: 'Live backend response' };
  } catch (error) {
    if (error instanceof DashboardApiError) throw error;
    if (error instanceof Error && (error.name === 'AbortError' || /fetch|network|failed to fetch/i.test(error.message))) {
      return {
        data: fallback,
        mode: 'demo',
        message: 'Backend unavailable; contract-compatible demo data is active and should be treated as non-authoritative.',
      };
    }
    throw error;
  }
}

function isProspectivityApiResponse(value: unknown): value is ProspectivityApiResponse {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) return false;
  const record = value as Record<string, unknown>;
  return (
    typeof record.available === 'boolean' &&
    typeof record.message === 'string' &&
    (record.mine_id === undefined || record.mine_id === null || typeof record.mine_id === 'string') &&
    (record.prospectivity_score === undefined || record.prospectivity_score === null || (typeof record.prospectivity_score === 'number' && record.prospectivity_score >= 0 && record.prospectivity_score <= 100)) &&
    (record.model_name === undefined || record.model_name === null || typeof record.model_name === 'string') &&
    (record.model_version === undefined || record.model_version === null || typeof record.model_version === 'string') &&
    (record.data_source === undefined || record.data_source === null || typeof record.data_source === 'string')
  );
}

function validatedCells(value: unknown): ProspectivityResult[] | null {
  if (!Array.isArray(value) || !value.every(isProspectivityResult)) return null;
  return value;
}

function fallbackProspectivity(message: string): ProspectivityDataResult {
  return {
    data: FALLBACK_PROSPECTIVITY,
    cells: [],
    mode: 'demo',
    message,
  };
}

export function loadProductionForecast(
  mineId: string,
  horizonDays: 7 | 30 | 90 = 7,
  baseUrl = apiBaseUrl,
  fetcher: Fetcher = fetch,
) {
  return requestOrFallback<ProductionForecastResult>(
    `/api/forecast/${encodeURIComponent(mineId)}?horizon_days=${horizonDays}`,
    FALLBACK_FORECAST,
    baseUrl,
    fetcher,
  );
}

export function loadShortfallRisk(
  mineId: string,
  baseUrl = apiBaseUrl,
  fetcher: Fetcher = fetch,
) {
  return requestOrFallback<ShortfallResult>(
    `/api/risk/${encodeURIComponent(mineId)}`,
    FALLBACK_SHORTFALL,
    baseUrl,
    fetcher,
  );
}

export async function loadProspectivity(
  baseUrl = apiBaseUrl,
  fetcher: Fetcher = fetch,
): Promise<ProspectivityDataResult> {
  const fallbackMessage = 'Prospectivity endpoint unavailable; prepared demonstration fixtures are shown.';
  if (!baseUrl) return fallbackProspectivity(fallbackMessage);

  try {
    const response = await fetcher(`${baseUrl}/api/prospectivity`);
    const payload: unknown = await response.json();
    if (!response.ok) throw new DashboardApiError(response.status, payload as ApiErrorResponse);

    const cells = validatedCells(payload);
    if (cells) {
      return { data: cells, cells, mode: 'live', message: 'Live backend response' };
    }

    if (typeof payload === 'object' && payload !== null && !Array.isArray(payload)) {
      const summary = payload as Record<string, unknown>;
      if (summary.available === true && typeof summary.message === 'string') {
        const data = [] as ProspectivityApiResponse;
        Object.assign(data, summary);
        return { data, cells: [], mode: 'live', message: 'Live backend response' };
      }
    }

    return fallbackProspectivity(fallbackMessage);
  } catch (error) {
    if (error instanceof DashboardApiError) throw error;
    return fallbackProspectivity(fallbackMessage);
  }
}
export async function checkDashboardApi(): Promise<DashboardConnectionState> {
  if (!apiBaseUrl) {
    return { mode: 'demo', message: 'Prepared sample data is active. Set VITE_API_BASE_URL to connect the project API.' };
  }

  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 4000);
  try {
    const response = await fetch(`${apiBaseUrl}/health`, { signal: controller.signal });
    if (!response.ok) throw new Error(`API returned ${response.status}`);
    return { mode: 'live', message: `Connected to ${apiBaseUrl}` };
  } catch {
    return { mode: 'demo', message: 'The project API is unavailable, so prepared sample data is shown.' };
  } finally {
    window.clearTimeout(timeout);
  }
}
