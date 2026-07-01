// Same-origin client: calls /api/* which Next rewrites to the FastAPI backend.
const BASE = process.env.NEXT_PUBLIC_API_URL ?? '';

export type ColumnType = 'numeric' | 'datetime' | 'categorical' | 'text';
export interface Column { name: string; type: ColumnType }

export interface Inferred {
  dateCol: string | null;
  metricCol: string | null;
  customerCol: string | null;
  defaultDimension: string | null;
  dimensionCols: string[];
  numericCols: string[];
  dateCols: string[];
}

export interface DatasetMeta {
  id: string;
  name: string;
  source: 'sample' | 'upload';
  rowCount: number;
  truncated: boolean;
  columns: Column[];
  inferred: Inferred;
  createdAt: string;
}

export interface Kpi {
  key: string;
  label: string;
  value: number | string | null;
  format: 'number' | 'integer' | 'percent' | 'text';
  numeric?: number | null;
}

export interface Analysis {
  params: Record<string, string | null>;
  kpis: Kpi[];
  trend: { period: string; value: number | null }[];
  byDimension: { label: string; value: number | null }[];
  share: { label: string; value: number | null }[];
  countByDimension: { label: string; value: number | null }[];
  dimensionValues: string[];
  dateRange: { min: string; max: string } | null;
  table: { columns: string[]; rows: (string | number | null)[][] };
}

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { cache: 'no-store', ...init });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) detail = body.detail;
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export interface AnalysisParams {
  metric?: string | null;
  date?: string | null;
  dimension?: string | null;
  from?: string | null;
  to?: string | null;
  filterValue?: string | null;
}

function query(params: AnalysisParams): string {
  const q = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== null && v !== '') q.set(k, String(v));
  }
  const s = q.toString();
  return s ? `?${s}` : '';
}

export const api = {
  health: () => req<{ status: string; db: string }>('/api/health'),
  list: () => req<DatasetMeta[]>('/api/datasets'),
  get: (id: string) => req<DatasetMeta & { sampleRows: Record<string, unknown>[] }>(`/api/datasets/${id}`),
  sample: () => req<DatasetMeta>('/api/datasets/sample', { method: 'POST' }),
  remove: (id: string) => req<{ ok: boolean }>(`/api/datasets/${id}`, { method: 'DELETE' }),
  analysis: (id: string, params: AnalysisParams) =>
    req<Analysis>(`/api/datasets/${id}/analysis${query(params)}`),
  reportUrl: (id: string, params: AnalysisParams) =>
    `${BASE}/api/datasets/${id}/report.pdf${query(params)}`,
  async upload(file: File): Promise<DatasetMeta> {
    const form = new FormData();
    form.append('file', file);
    return req<DatasetMeta>('/api/datasets/upload', { method: 'POST', body: form });
  },
};
