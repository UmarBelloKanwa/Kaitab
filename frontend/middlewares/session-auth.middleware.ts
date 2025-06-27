import { NextRequest, NextResponse } from 'next/server';
import { languages } from '../app/i18n/settings';
import { decodeJwt } from './auth-flow.middleware';

const publicRoutes = [
    '/', '/log-in', '/sign-up', '/forgot-password', '/about',
    '/contact-us', '/privacy-policy', '/terms-of-service'
];

function isPublicRoute(pathname: string) {
    const segments = pathname.split('/');
    const route = `/${segments.slice(2).join('/')}`;
    return publicRoutes.some(publicPath =>
        route === publicPath || route.startsWith(`${publicPath}/`)
    );
}

export default async function authSessionMiddleware(req: NextRequest): Promise<NextResponse | void> {
    const { pathname } = req.nextUrl;
    const isPublic = isPublicRoute(pathname);
    const token = req.cookies.get('access_token')?.value;
    const lng = languages.find(loc => pathname.startsWith(`/${loc}`)) || languages[0];

    // Only run for non-public routes
    if (!isPublic && !token) {
        if (pathname.endsWith('/log-in')) {
            return;
        }
        // Get language from path or fallback
        const loginUrl = new URL(`/${lng}/log-in`, req.url);
        // loginUrl.searchParams.set('redirect', req.nextUrl.pathname); // We don't need this
        return NextResponse.redirect(loginUrl);
    } else if (token) {
        // If user is authenticated, redirect from login or signup to home
        if (pathname.startsWith('/log-in') || pathname.startsWith('/sign-up')) {
            return NextResponse.redirect(new URL(`/${lng}`, req.url));
        }
        // Check is_profile_completed in JWT
        const jwt = await decodeJwt(token);
        if (jwt && jwt.is_profile_completed == "false") {
            if (!pathname.startsWith(`/${lng}/user-info`)) {
                return NextResponse.redirect(new URL(`/${lng}/user-info`, req.url));
            }
        } else if (jwt && jwt.is_profile_completed == "yet") {
            if (!pathname.startsWith(`/${lng}/user-interests`)) {
                return NextResponse.redirect(new URL(`/${lng}/user-interests`, req.url));
            }
        } else if (jwt && jwt.is_profile_completed == "true") {
            // If profile is completed
            if (pathname.startsWith(`/${lng}/user-info`) || pathname.startsWith(`/${lng}/user-interests`)) {
                return NextResponse.redirect(new URL(`/${lng}/`, req.url));
            }
        }
    }
}