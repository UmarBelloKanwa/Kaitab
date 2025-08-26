import { NextRequest, NextResponse } from 'next/server';
import * as authConst from '@constants/auth-flow';
import { jwtVerify } from 'jose';

export async function decodeJwt(cookie: string | undefined) {
    if (!cookie) return null;
    try {
        const JWT_SECRET_KEY = new TextEncoder().encode(process.env.JWT_SECRET_KEY!);
        const ALGORITHM = process.env.ALGORITHM!;
        const { payload } = await jwtVerify(cookie, JWT_SECRET_KEY, { algorithms: [ALGORITHM] });
        return JSON.parse(JSON.stringify(payload));
    } catch (err) {
        console.log(err);
        return null;
    }
}

export default async function authFlowMiddleware(req: NextRequest) {
    const { pathname } = req.nextUrl;
    const route = pathname.replace(/\/$/, '') || '/';
    const isAuthStep = /^\/(log-in|sign-up|reset-password)\/.+/.test(`${route}`);

    // Because is auth is if auth-flow/some-step, not just auth-flow/ 
    if (!isAuthStep && !route.endsWith(authConst.RESET_PASSWORD)) {
        return false;
    }
    // Only run JWT verification for sign-up routes
    const authFlowPayload = req.headers.get('x-auth-flow-payload');
    const authCookie = req.cookies.get('auth_flow')?.value;
    let authFlow;

    if (!authCookie) {
        const url = `/${authConst.LOGIN}`;
        return NextResponse.redirect(new URL(url, req.url));
    }

    if (authFlowPayload) {
        try {
            authFlow = JSON.parse(authFlowPayload);
        } catch {
            authFlow = null;
        }
    } else {
        authFlow = await decodeJwt(authCookie);
        if (authFlow) {
            // Attach to headers for downstream use
            req.headers.set('x-auth-flow-payload', JSON.stringify(authFlow));
        }
    }

    if (route === authConst.RESET_PASSWORD) { // if it is just reset-password but no contact
        if (!authFlow || !authFlow?.contact) {
            const url = `/${authConst.LOGIN}`;
            return NextResponse.redirect(new URL(url, req.url));
        }
        return NextResponse.next();
    }

    if (!authFlow || !authFlow?.contact) {
        const url = route.startsWith(authConst.CREATE_ACCOUNT) ? `${authConst.CREATE_ACCOUNT}` : `${authConst.LOGIN}`;
        return NextResponse.redirect(new URL(url, req.url));
    }

    const url = authConst.authFlowToUrl(authFlow?.flow_type, authFlow?.step);

    if (
        (route.startsWith(authConst.CREATE_ACCOUNT) && (
            !authFlow || authFlow?.flow_type !== authConst.FLOW_TYPE.SIGNUP ||
            (route === authConst.CREATE_ACCOUNT_PASSWORD && authFlow.step !== authConst.SIGNUP_STEPS.PASSWORD) ||
            (route === authConst.CREATE_ACCOUNT_OTP && authFlow.step !== authConst.SIGNUP_STEPS.OTP)
        )) ||

        (route.startsWith(authConst.LOGIN) && (
            !authFlow || authFlow?.flow_type !== authConst.FLOW_TYPE.LOGIN ||
            (route === authConst.LOGIN_PASSWORD && authFlow.step !== authConst.LOGIN_STEPS.PASSWORD)
        )) ||

        (route.startsWith(authConst.RESET_PASSWORD) && (
            !authFlow || authFlow?.flow_type !== authConst.FLOW_TYPE.RESET_PASSWORD ||
            (route == authConst.RESET_PASSWORD_OTP && authFlow.step != authConst.RESET_PASSWORD_STEPS.OTP) ||
            (route == authConst.RESET_PASSWORD_RESET && authFlow.step != authConst.RESET_PASSWORD_STEPS.NEW_PASSWORD)
        )) ||

        // If user log in without verifying OTP
        (route != authConst.CREATE_ACCOUNT_OTP && authFlow.step == authConst.SIGNUP_STEPS.OTP)
    ) {
        return NextResponse.redirect(new URL(url, req.url));
    }
};