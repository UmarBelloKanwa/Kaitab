import { NextConfig } from 'next';
import createNextIntlPlugin from 'next-intl/plugin';

const withNextIntl = createNextIntlPlugin();

const config: NextConfig = {
    async rewrites() {
        const apiTarget = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://127.0.0.1:8000/api/py/';
        return [
            {
                source: '/api/py/:path*',
                destination: `${apiTarget}:path*`, // Proxy to FastAPI
            },
        ];
    },
};

export default withNextIntl(config);
