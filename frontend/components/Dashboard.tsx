'use client';

import { useCallback, useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import { Loader2 } from 'lucide-react';
import { useTranslations } from 'next-intl';
import { api, type Analysis, type DatasetMeta } from '@/lib/api';
import TopBar from './TopBar';
import UploadZone from './UploadZone';
import DatasetSidebar from './DatasetSidebar';
import Controls, { type Filters } from './Controls';
import KpiCards from './KpiCards';
import { BreakdownBar, ShareDonut, TrendChart } from './Charts';
import DataTable from './DataTable';

function initFilters(d: DatasetMeta): Filters {
  return {
    metric: d.inferred.metricCol,
    date: d.inferred.dateCol,
    dimension: d.inferred.defaultDimension,
    from: null,
    to: null,
    filterValue: null,
  };
}

function ChartCard({ title, children, className }: { title: string; children: ReactNode; className?: string }) {
  return (
    <div className={`card p-4 ${className ?? ''}`}>
      <h3 className="font-bold mb-3">{title}</h3>
      {children}
    </div>
  );
}

export default function Dashboard() {
  const tc = useTranslations('charts');
  const te = useTranslations('empty');
  const td = useTranslations('datasets');
  const tf = useTranslations('footer');
  const ta = useTranslations('app');

  const [datasets, setDatasets] = useState<DatasetMeta[]>([]);
  const [currentId, setCurrentId] = useState<string | null>(null);
  const [dataset, setDataset] = useState<DatasetMeta | null>(null);
  const [filters, setFilters] = useState<Filters | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [booting, setBooting] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [showUpload, setShowUpload] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refreshList = useCallback(async () => {
    const list = await api.list();
    setDatasets(list);
    return list;
  }, []);

  const selectDataset = useCallback(async (id: string) => {
    setError(null);
    setShowUpload(false);
    setAnalysis(null);
    const d = await api.get(id);
    setCurrentId(id);
    setDataset(d);
    setFilters(initFilters(d));
  }, []);

  // Boot: load list, select the most recent dataset if any.
  useEffect(() => {
    (async () => {
      try {
        const list = await refreshList();
        if (list.length) await selectDataset(list[0].id);
      } catch (e) {
        setError(e instanceof Error ? e.message : String(e));
      } finally {
        setBooting(false);
      }
    })();
  }, [refreshList, selectDataset]);

  // Re-run analysis whenever the dataset or filters change.
  useEffect(() => {
    if (!currentId || !filters) return;
    let active = true;
    (async () => {
      try {
        const a = await api.analysis(currentId, filters);
        if (active) setAnalysis(a);
      } catch (e) {
        if (active) setError(e instanceof Error ? e.message : String(e));
      }
    })();
    return () => {
      active = false;
    };
  }, [currentId, filters]);

  const handleFile = useCallback(
    async (file: File) => {
      setUploading(true);
      setError(null);
      try {
        const meta = await api.upload(file);
        await refreshList();
        await selectDataset(meta.id);
      } catch (e) {
        setError(e instanceof Error ? e.message : String(e));
      } finally {
        setUploading(false);
      }
    },
    [refreshList, selectDataset],
  );

  const handleSample = useCallback(async () => {
    setUploading(true);
    setError(null);
    try {
      const meta = await api.sample();
      await refreshList();
      await selectDataset(meta.id);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setUploading(false);
    }
  }, [refreshList, selectDataset]);

  const handleDelete = useCallback(
    async (id: string) => {
      if (!window.confirm(td('confirm'))) return;
      await api.remove(id);
      const list = await refreshList();
      if (id === currentId) {
        if (list.length) {
          await selectDataset(list[0].id);
        } else {
          setCurrentId(null);
          setDataset(null);
          setAnalysis(null);
          setFilters(null);
        }
      }
    },
    [currentId, refreshList, selectDataset, td],
  );

  const handleDownload = useCallback(() => {
    if (!currentId || !filters) return;
    setDownloading(true);
    window.open(api.reportUrl(currentId, filters), '_blank');
    window.setTimeout(() => setDownloading(false), 1400);
  }, [currentId, filters]);

  const hasData = Boolean(dataset && filters);

  return (
    <div className="min-h-screen flex flex-col">
      <TopBar />

      <main className="mx-auto w-full max-w-7xl px-4 py-5 flex-1">
        {booting ? (
          <div className="grid place-items-center py-24 muted">
            <Loader2 className="animate-spin" />
          </div>
        ) : !hasData ? (
          <div className="max-w-2xl mx-auto text-center pt-8">
            <h1 className="text-2xl font-extrabold">{te('title')}</h1>
            <p className="muted mt-2">{te('desc')}</p>
            <div className="mt-6">
              <UploadZone onFile={handleFile} onSample={handleSample} busy={uploading} error={error} />
            </div>
          </div>
        ) : (
          <div className="flex flex-col lg:flex-row gap-4">
            <div className="lg:w-64 shrink-0">
              <DatasetSidebar
                datasets={datasets}
                currentId={currentId}
                onSelect={selectDataset}
                onNew={() => setShowUpload(true)}
                onDelete={handleDelete}
              />
            </div>

            <div className="flex-1 min-w-0 space-y-4">
              {showUpload && (
                <div className="card p-4">
                  <UploadZone onFile={handleFile} onSample={handleSample} busy={uploading} error={error} />
                </div>
              )}

              <div className="flex items-baseline justify-between gap-3 flex-wrap">
                <h2 className="text-lg font-extrabold truncate">{dataset!.name}</h2>
                <span className="text-xs muted">{td('records', { count: dataset!.rowCount })}</span>
              </div>
              {dataset!.truncated && (
                <p className="text-xs text-amber-600 dark:text-amber-400">{td('truncated', { n: dataset!.rowCount })}</p>
              )}

              <Controls
                dataset={dataset!}
                analysis={analysis}
                filters={filters!}
                onChange={setFilters}
                onReset={() => setFilters(initFilters(dataset!))}
                onDownload={handleDownload}
                downloading={downloading}
              />

              {error && <p className="text-sm text-red-500">{error}</p>}

              {!analysis ? (
                <div className="grid place-items-center py-16 muted">
                  <Loader2 className="animate-spin" />
                </div>
              ) : (
                <>
                  {analysis.kpis.length > 0 && <KpiCards kpis={analysis.kpis} />}

                  <div className="grid lg:grid-cols-2 gap-4">
                    <ChartCard title={tc('trend')} className="lg:col-span-2">
                      {analysis.trend.length >= 2 ? (
                        <TrendChart data={analysis.trend} />
                      ) : (
                        <p className="muted text-sm py-10 text-center">{tc('noDate')}</p>
                      )}
                    </ChartCard>

                    <ChartCard title={tc('breakdown', { dim: filters!.dimension ?? '' })}>
                      {analysis.byDimension.length > 0 ? (
                        <BreakdownBar data={analysis.byDimension} />
                      ) : (
                        <p className="muted text-sm py-10 text-center">{tc('noDimension')}</p>
                      )}
                    </ChartCard>

                    <ChartCard title={tc('share')}>
                      {analysis.share.length >= 2 ? (
                        <ShareDonut data={analysis.share} />
                      ) : (
                        <p className="muted text-sm py-10 text-center">{tc('noDimension')}</p>
                      )}
                    </ChartCard>
                  </div>

                  <DataTable table={analysis.table} />
                </>
              )}
            </div>
          </div>
        )}
      </main>

      <footer className="border-t mt-8" style={{ borderColor: 'var(--border)' }}>
        <div className="mx-auto max-w-7xl px-4 py-5 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs muted">
          <span>{tf('tagline')}</span>
          <span>&copy; 2026 {ta('title')}. {tf('rights')}</span>
        </div>
      </footer>
    </div>
  );
}
