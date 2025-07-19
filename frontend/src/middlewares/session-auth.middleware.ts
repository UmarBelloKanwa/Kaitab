import { NextRequest, NextResponse } from 'next/server';
import { decodeJwt } from './auth-flow.middleware';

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
    const token = process.env.NODE_ENV === 'development' ? req.cookies.get('access_token')?.value : "Yes it existed";

    // Only run for non-public routes
    if (!isPublic && !token) {
        // If is public but not token
        if (isPublic) {
            return;
        }
        const loginUrl = new URL(`/log-in`, req.url);
        return NextResponse.redirect(loginUrl);
    } else if (token) {
        // If user is authenticated, redirect from login or signup to home
        if (pathname.startsWith('/log-in') || pathname.startsWith('/sign-up')) {
            return NextResponse.redirect(new URL(`/`, req.url));
        }
        // Check is_profile_completed in JWT
        const jwt = process.env.NODE_ENV === 'development' ? await decodeJwt(token) : {
            "exp": "1111",
            "sub": "ab12bujwavw",
            "is_profile_completed": "true"
        };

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
    }
    return false; // Allow the request to continue if no conditions are met
}