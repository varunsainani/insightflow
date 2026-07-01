import createNextIntlPlugin from 'next-intl/plugin';

const withNextIntl = createNextIntlPlugin('./i18n/request.ts');

/** @type {import('next').NextConfig} */
const nextConfig = {
  async rewrites() {
    const target = process.env.API_PROXY_TARGET || 'http://127.0.0.1:8000';
    return [{ source: '/api/:path*', destination: `${target}/api/:path*` }];
  },
};

export default withNextIntl(nextConfig);
