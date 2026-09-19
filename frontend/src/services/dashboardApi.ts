import { ApiErrorResponse, ProductionForecastResult, ShortfallResult } from '../types';
import { FALLBACK_FORECAST, FALLBACK_SHORTFALL } from '../data/contractFallback';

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
