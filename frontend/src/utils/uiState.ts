export const REPORTING_PERIODS = [
  'Q1 2026 - Week 9 (Feb 23-Mar 1)',
  'Q1 2026 - Week 10 (Mar 2-8)',
  'Q1 2026 - Week 11 (Mar 9-15)',
] as const;

export function hasDisplayData<T>(items: T[] | null | undefined): boolean {
  return Array.isArray(items) && items.length > 0;
}

export function readableApiError(error: unknown): string {
  if (error instanceof Error && error.name === 'AbortError') return 'The request timed out. Please retry.';
  if (error instanceof Error && error.message.trim()) return error.message;
  return 'Data could not be loaded. Please retry.';
}

export function nextTheme(current: 'light' | 'dark'): 'light' | 'dark' {
  return current === 'dark' ? 'light' : 'dark';
}

export function shouldShowRiskIndicator(riskAcknowledged: boolean): boolean {
  return !riskAcknowledged;
}

export function themeIconName(isDarkMode: boolean): 'moon' | 'sun' {
  return isDarkMode ? 'moon' : 'sun';
}
