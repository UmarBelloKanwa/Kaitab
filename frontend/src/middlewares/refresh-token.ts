import { NextRequest, NextResponse } from 'next/server';

export default async function refreshAccessToken(req: NextRequest) {
    try {

        const refreshResponse = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}auth/refresh`, {
            method: 'POST',
            credentials: 'include', // Required to send cookies
            headers: {
                'Content-Type': 'application/json',
                'Cookie': req.headers.get('cookie') || '',
            },
        });

        if (refreshResponse.ok) {
            // Forward new cookies from backend
            const newResponse = NextResponse.next();
            const setCookies = refreshResponse.headers.getSetCookie?.() ?? [];

            setCookies.forEach(cookie => {
                newResponse.headers.append('Set-Cookie', cookie);
            });

            // So it's used below
            return newResponse; // Allow request to continue with refreshed token
        } else {
            const errorText = await refreshResponse.text();
            console.error("Refresh token failed:", refreshResponse.status, errorText);

            // Refresh failed — redirect to login
            return NextResponse.redirect(new URL('/log-in', req.url));
        }
    } catch (err) {
        console.log("refresh", err);
        return NextResponse.redirect(new URL('/log-in', req.url));
    }
}

