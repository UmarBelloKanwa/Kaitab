import { NextRequest, NextResponse } from 'next/server';
import { languages } from '../app/i18n/settings';

const publicRoutes = [
    '/', '/log-in', '/sign-up', '/forgot-password', '/about',
    '/contact', '/privacy-policy', '/terms-of-service'
];

function isPublicRoute(pathname: string) {
    const segments = pathname.split('/');
    const route = `/${segments.slice(2).join('/')}`;
    return publicRoutes.some(publicPath =>
        route === publicPath || route.startsWith(`${publicPath}/`)
    );
}

export default function authSessionMiddleware(req: NextRequest): NextResponse | void {
    const { pathname } = req.nextUrl;
    const isPublic = isPublicRoute(pathname);
    const token = req.cookies.get('access_token')?.value;

    // Only run for non-public routes
    if (!isPublic && !token) {
        if (pathname.endsWith('/log-in')) {
            return;
        }
        // Get language from path or fallback
        const lng = languages.find(loc => pathname.startsWith(`/${loc}`)) || languages[0];
        const loginUrl = new URL(`/${lng}/log-in`, req.url);
        //loginUrl.searchParams.set('redirect', req.nextUrl.pathname);
        //return NextResponse.redirect(loginUrl);
    }
}