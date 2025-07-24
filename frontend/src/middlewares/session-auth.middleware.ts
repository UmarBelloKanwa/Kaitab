import { NextRequest, NextResponse } from 'next/server';
import { decodeJwt } from './auth-flow.middleware';
import refreshAccessToken from './refresh-token';

const authRoutes = [
    '/log-in', '/sign-up', '/reset-password',
];

const publicRoutes = [
    '/', '/about', '/contact-us', '/privacy-policy',
    '/terms-of-service', ...authRoutes,
];

function isAuthRoutes(pathname: string) {
    // Remove trailing slash for consistency
    const route = pathname.replace(/\/$/, '') || '/';
    return authRoutes.some(authPath => route === authPath || route.startsWith(`${authPath}/`));
}

function isPublicRoute(pathname: string) {
    // Remove trailing slash for consistency
    const route = pathname.replace(/\/$/, '') || '/';
    return publicRoutes.some(publicPath =>
        route === publicPath || route.startsWith(`${publicPath}/`)
    );
}

export default async function authSessionMiddleware(req: NextRequest) {
    const { pathname } = req.nextUrl;
    const isPublic = isPublicRoute(pathname);
    const isAuth = isAuthRoutes(pathname);
    const token = req.cookies.get('access_token')?.value
    const refreshToken = req.cookies.get('refresh_token')?.value;

    // Only run for non-public routes
    if (!isPublic && !token && !refreshToken) {
        // If is public but not token
        if (isPublic) {
            return;
        }
        const loginUrl = new URL(`/log-in`, req.url);
        return NextResponse.redirect(loginUrl);
    } else if (token && refreshToken) {

        if (pathname.startsWith('/log-in') || pathname.startsWith('/sign-up')) {
            return NextResponse.redirect(new URL(`/`, req.url));
        }

        const jwt = await decodeJwt(token);

        // If user is authenticated, redirect from login or signup to home
        if (pathname.startsWith('/log-in') || pathname.startsWith('/sign-up')) {
            if (jwt) { return NextResponse.redirect(new URL(`/`, req.url)); }
            // If JWT is invalid, allow access to login and signup, otherwise redirect to login
            else { return false; }
        }

        if (!jwt) {
            // If JWT is invalid, allow access to login and signup, otherwise redirect to login
            if (isPublic) {
                return false;
            }

            const loginUrl = new URL(`/log-in`, req.url);
            return NextResponse.redirect(loginUrl);
        }
        if (jwt.is_profile_completed == "false") {
            if (!pathname.startsWith(`/user-info`)) {
                return NextResponse.redirect(new URL(`/user-info`, req.url));
            }
        } else if (jwt.is_profile_completed == "yet") {
            if (!pathname.startsWith(`/user-interests`)) {
                return NextResponse.redirect(new URL(`/user-interests`, req.url));
            }
        } else if (jwt.is_profile_completed == "true") {
            // If profile is completed
            if (pathname.startsWith(`/user-info`) || isAuth ||
                pathname.startsWith(`/user-interests`)) {
                return NextResponse.redirect(new URL(`/`, req.url));
            }
        }
    } else if (!token && refreshToken) {
        if (isAuth) {
            return NextResponse.redirect(new URL("/", req.url));
        }
        const response = refreshAccessToken(req);

        return response;
    }
    return false; // Allow the request to continue if no conditions are met
}