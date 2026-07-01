'use client';

import type { ReactNode } from 'react';
import { Download, Loader2, RotateCcw } from 'lucide-react';
import { useTranslations } from 'next-intl';
import type { Analysis, DatasetMeta } from '@/lib/api';

export interface Filters {
  metric: string | null;
  date: string | null;
  dimension: string | null;
  from: string | null;
  to: string | null;
  filterValue: string | null;
}

interface Props {
  dataset: DatasetMeta;
  analysis: Analysis | null;
  filters: Filters;
  onChange: (f: Filters) => void;
  onReset: () => void;
  onDownload: () => void;
  downloading: boolean;
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="flex flex-col gap-1">
      <span className="text-[11px] muted font-medium">{label}</span>
      {children}
    </label>
  );
}

export default function Controls({ dataset, analysis, filters, onChange, onReset, onDownload, downloading }: Props) {
  const t = useTranslations('controls');
  const numeric = dataset.inferred.numericCols;
  const dates = dataset.inferred.dateCols;
  const dims = dataset.inferred.dimensionCols;

  const set = (patch: Partial<Filters>) => onChange({ ...filters, ...patch });

  return (
    <div className="card p-3 flex flex-wrap items-end gap-3">
      {numeric.length > 0 && (
        <Field label={t('metric')}>
          <select className="field" value={filters.metric ?? ''} onChange={(e) => set({ metric: e.target.value || null })}>
            {numeric.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </Field>
      )}

      {dates.length > 0 && (
        <Field label={t('date')}>
          <select className="field" value={filters.date ?? ''} onChange={(e) => set({ date: e.target.value || null })}>
            {dates.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </Field>
      )}

      {dims.length > 0 && (
        <Field label={t('groupBy')}>
          <select
            className="field"
            value={filters.dimension ?? ''}
            onChange={(e) => set({ dimension: e.target.value || null, filterValue: null })}
          >
            {dims.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </Field>
      )}

      {analysis && analysis.dimensionValues.length > 0 && (
        <Field label={t('category')}>
          <select
            className="field"
            value={filters.filterValue ?? ''}
            onChange={(e) => set({ filterValue: e.target.value || null })}
          >
            <option value="">{t('all')}</option>
            {analysis.dimensionValues.map((v) => (
              <option key={v} value={v}>{v}</option>
            ))}
          </select>
        </Field>
      )}

      {filters.date && analysis?.dateRange && (
        <>
          <Field label={t('from')}>
            <input
              type="date"
              className="field"
              min={analysis.dateRange.min}
              max={analysis.dateRange.max}
              value={filters.from ?? ''}
              onChange={(e) => set({ from: e.target.value || null })}
            />
          </Field>
          <Field label={t('to')}>
            <input
              type="date"
              className="field"
              min={analysis.dateRange.min}
              max={analysis.dateRange.max}
              value={filters.to ?? ''}
              onChange={(e) => set({ to: e.target.value || null })}
            />
          </Field>
        </>
      )}

      <div className="ml-auto flex items-end gap-2">
        <button className="btn btn-ghost" onClick={onReset}>
          <RotateCcw size={15} />
          {t('reset')}
        </button>
        <button className="btn btn-primary" onClick={onDownload} disabled={downloading}>
          {downloading ? <Loader2 size={15} className="animate-spin" /> : <Download size={15} />}
          {downloading ? t('preparing') : t('download')}
        </button>
      </div>
    </div>
  );
}
