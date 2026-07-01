'use client';

import { Database, FileSpreadsheet, Plus, Sparkles, Trash2 } from 'lucide-react';
import { useTranslations } from 'next-intl';
import type { DatasetMeta } from '@/lib/api';

interface Props {
  datasets: DatasetMeta[];
  currentId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
}

export default function DatasetSidebar({ datasets, currentId, onSelect, onNew, onDelete }: Props) {
  const t = useTranslations('datasets');
  return (
    <aside className="card p-3">
      <div className="flex items-center justify-between mb-2">
        <h3 className="font-bold text-sm flex items-center gap-2">
          <Database size={15} />
          {t('title')}
        </h3>
        <button className="btn btn-ghost !py-1 !px-2 text-xs" onClick={onNew}>
          <Plus size={14} />
          {t('new')}
        </button>
      </div>

      {datasets.length === 0 && <p className="text-xs muted p-2">{t('empty')}</p>}

      <ul className="space-y-1">
        {datasets.map((d) => (
          <li key={d.id}>
            <div
              className={`group flex items-center gap-2 rounded-lg px-2 py-2 cursor-pointer transition ${
                d.id === currentId ? 'bg-brand-50 dark:bg-brand-900/30' : 'hover:bg-black/[0.03] dark:hover:bg-white/[0.04]'
              }`}
              onClick={() => onSelect(d.id)}
            >
              {d.source === 'sample' ? (
                <Sparkles size={14} className="text-brand-500 shrink-0" />
              ) : (
                <FileSpreadsheet size={14} className="muted shrink-0" />
              )}
              <div className="min-w-0 flex-1">
                <div className="text-xs font-semibold truncate">{d.name}</div>
                <div className="text-[10px] muted">{t('records', { count: d.rowCount })}</div>
              </div>
              <button
                className="opacity-0 group-hover:opacity-100 muted hover:text-red-500 transition"
                onClick={(e) => {
                  e.stopPropagation();
                  onDelete(d.id);
                }}
                aria-label={t('delete')}
              >
                <Trash2 size={13} />
              </button>
            </div>
          </li>
        ))}
      </ul>
    </aside>
  );
}
