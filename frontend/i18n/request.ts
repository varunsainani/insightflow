import { getRequestConfig } from 'next-intl/server';
import { cookies, headers } from 'next/headers';

export const locales = ['en', 'es', 'pt'] as const;
export const defaultLocale = 'en';

export default getRequestConfig(async () => {
  const cookieStore = await cookies();
  let locale = cookieStore.get('NEXT_LOCALE')?.value;

  if (!locale || !locales.includes(locale as (typeof locales)[number])) {
    const accept = (await headers()).get('accept-language')?.toLowerCase() ?? '';
    locale = locales.find((l) => accept.includes(l)) ?? defaultLocale;
  }

  return {
    locale,
    messages: (await import(`../messages/${locale}.json`)).default,
  };
});
