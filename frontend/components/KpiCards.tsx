'use client';

import { useLocale, useTranslations } from 'next-intl';
import type { Kpi } from '@/lib/api';
import { fmtInt, fmtNumber, fmtPercent } from '@/lib/format';

const ACCENTS = ['#6366f1', '#0ea5e9', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6', '#14b8a6', '#ef4444'];

export default function KpiCards({ kpis }: { kpis: Kpi[] }) {
  const locale = useLocale();
  const t = useTranslations('kpi');

  function label(k: Kpi): string {
    switch (k.key) {
      case 'total':
        return `${t('total')} ${k.label}`;
      case 'average':
        return `${t('average')} ${k.label}`;
      case 'records':
        return t('records');
      case 'customers':
        return `${t('unique')} ${k.label}`;
      case 'growth':
        return t('growth');
      case 'best':
        return t('bestPeriod');
      default:
        return k.label;
    }
  }

  function value(k: Kpi): string {
    if (k.format === 'integer') return fmtInt(k.value as number, locale);
    if (k.format === 'percent') return fmtPercent(k.value as number, locale);
    if (k.format === 'text') return String(k.value ?? '-');
    return fmtNumber(k.value as number, locale);
  }

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
      {kpis.map((k, i) => (
        <div key={k.key} className="card p-4" style={{ borderLeft: `3px solid ${ACCENTS[i % ACCENTS.length]}` }}>
          <div className="text-xl font-extrabold tracking-tight truncate">{value(k)}</div>
          <div className="text-[11px] muted mt-0.5 capitalize truncate">{label(k)}</div>
        </div>
      ))}
    </div>
  );
}
