export type ConnectionMode = 'loading' | 'live' | 'demo';

export interface DashboardConnectionState {
  mode: ConnectionMode;
  message: string;
}

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, '');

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
