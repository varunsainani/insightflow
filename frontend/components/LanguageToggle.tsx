'use client';

import type { ChangeEvent } from 'react';
import { useLocale, useTranslations } from 'next-intl';
import { useRouter } from 'next/navigation';

const LOCALES = [
  { code: 'en', label: 'English' },
  { code: 'es', label: 'Espanol' },
  { code: 'pt', label: 'Portugues' },
];

export default function LanguageToggle() {
  const locale = useLocale();
  const router = useRouter();
  const t = useTranslations('nav');

  function change(e: ChangeEvent<HTMLSelectElement>) {
    document.cookie = `NEXT_LOCALE=${e.target.value};path=/;max-age=31536000`;
    router.refresh();
  }

  return (
    <select
      value={locale}
      onChange={change}
      aria-label={t('language')}
      className="field !py-2 cursor-pointer max-w-[8.5rem]"
    >
      {LOCALES.map((l) => (
        <option key={l.code} value={l.code}>
          {l.label}
        </option>
      ))}
    </select>
  );
}
