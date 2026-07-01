'use client';

import { BarChart3 } from 'lucide-react';
import { useTranslations } from 'next-intl';
import ThemeToggle from './ThemeToggle';
import LanguageToggle from './LanguageToggle';

export default function TopBar() {
  const t = useTranslations('app');
  return (
    <header
      className="sticky top-0 z-20 border-b"
      style={{ borderColor: 'var(--border)', background: 'var(--card)' }}
    >
      <div className="mx-auto max-w-7xl px-4 py-3 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <span className="grid place-items-center w-9 h-9 rounded-xl bg-brand-600 text-white">
            <BarChart3 size={18} />
          </span>
          <div>
            <div className="font-extrabold leading-none">{t('title')}</div>
            <div className="text-[11px] muted hidden sm:block">{t('tagline')}</div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <LanguageToggle />
          <ThemeToggle />
        </div>
      </div>
    </header>
  );
}
