'use client';

import { useTranslations } from 'next-intl';
import type { Analysis } from '@/lib/api';

export default function DataTable({ table }: { table: Analysis['table'] }) {
  const t = useTranslations('table');
  if (!table?.columns?.length) return null;

  return (
    <div className="card p-4">
      <h3 className="font-bold mb-3">{t('title')}</h3>
      <div className="overflow-x-auto">
        <table className="w-full text-sm border-collapse">
          <thead>
            <tr className="text-left muted border-b" style={{ borderColor: 'var(--border)' }}>
              {table.columns.map((c) => (
                <th key={c} className="py-2 pr-5 font-semibold whitespace-nowrap">{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {table.rows.map((row, i) => (
              <tr key={i} className="border-b" style={{ borderColor: 'var(--border)' }}>
                {row.map((cell, j) => (
                  <td key={j} className="py-2 pr-5 whitespace-nowrap">{cell === null ? '-' : String(cell)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
