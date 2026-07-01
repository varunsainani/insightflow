export function fmtNumber(v: number | null | undefined, locale: string): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '-';
  const abs = Math.abs(v);
  const maximumFractionDigits = abs >= 1000 || Number.isInteger(v) ? 0 : 2;
  return new Intl.NumberFormat(locale, { maximumFractionDigits }).format(v);
}

export function fmtInt(v: number | null | undefined, locale: string): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '-';
  return new Intl.NumberFormat(locale, { maximumFractionDigits: 0 }).format(v);
}

export function fmtCompact(v: number | null | undefined, locale: string): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '-';
  return new Intl.NumberFormat(locale, { notation: 'compact', maximumFractionDigits: 1 }).format(v);
}

export function fmtPercent(v: number | null | undefined, locale: string): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '-';
  const sign = v > 0 ? '+' : '';
  return `${sign}${new Intl.NumberFormat(locale, { maximumFractionDigits: 1 }).format(v)}%`;
}

export function fmtMonth(period: string, locale: string): string {
  // period is "YYYY-MM"
  const [y, m] = period.split('-').map(Number);
  if (!y || !m) return period;
  return new Intl.DateTimeFormat(locale, { month: 'short', year: '2-digit' }).format(new Date(y, m - 1, 1));
}
