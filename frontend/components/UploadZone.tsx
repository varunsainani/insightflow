'use client';

import { useRef, useState } from 'react';
import { Loader2, Sparkles, UploadCloud } from 'lucide-react';
import { useTranslations } from 'next-intl';

interface Props {
  onFile: (file: File) => void;
  onSample: () => void;
  busy: boolean;
  error?: string | null;
}

export default function UploadZone({ onFile, onSample, busy, error }: Props) {
  const t = useTranslations('upload');
  const te = useTranslations('empty');
  const inputRef = useRef<HTMLInputElement>(null);
  const [drag, setDrag] = useState(false);

  function pick(files: FileList | null) {
    if (files && files[0]) onFile(files[0]);
  }

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDrag(true);
      }}
      onDragLeave={() => setDrag(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDrag(false);
        pick(e.dataTransfer.files);
      }}
      className="rounded-2xl border-2 border-dashed p-8 text-center transition"
      style={{ borderColor: drag ? '#6366f1' : 'var(--border)', background: drag ? 'rgba(99,102,241,0.06)' : 'transparent' }}
    >
      {busy ? (
        <div className="flex flex-col items-center gap-2 muted py-4">
          <Loader2 className="animate-spin" />
          <span>{t('analyzing')}</span>
        </div>
      ) : (
        <>
          <div className="mx-auto w-12 h-12 grid place-items-center rounded-full bg-brand-100 text-brand-600 mb-3">
            <UploadCloud />
          </div>
          <p className="font-semibold">{t('drop')}</p>
          <p className="text-xs muted mt-1">{t('max')}</p>
          <div className="flex flex-wrap items-center justify-center gap-2 mt-4">
            <button className="btn btn-primary" onClick={() => inputRef.current?.click()}>
              {t('browse')}
            </button>
            <span className="text-xs muted">{te('or')}</span>
            <button className="btn btn-ghost" onClick={onSample}>
              <Sparkles size={15} />
              {te('sample')}
            </button>
          </div>
          {error && <p className="text-xs text-red-500 mt-3">{error}</p>}
        </>
      )}
      <input ref={inputRef} type="file" accept=".csv,.xlsx,.xls" hidden onChange={(e) => pick(e.target.files)} />
    </div>
  );
}
