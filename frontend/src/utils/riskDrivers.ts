export function formatRiskDrivers(drivers: string[] | null | undefined): string {
  return drivers?.length ? drivers.join(', ') : 'Not provided';
}
