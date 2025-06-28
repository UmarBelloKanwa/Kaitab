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
        return null;
    }
}

export default async function authFlowMiddleware(req: NextRequest) {
    const { pathname } = req.nextUrl;
    const pathParts = pathname.split('/').filter(Boolean);
    const lng = pathParts[0] || 'en';
    const route = pathParts.slice(1).join('/');
    const isAuthStep = /^\/(log-in|sign-up)\/.+/.test(`/${route}`);

    if (!isAuthStep) {
        return false;
    }

    // Only run JWT verification for sign-up routes
    let authFlowPayload = req.headers.get('x-auth-flow-payload');
    let authFlow;
    if (authFlowPayload) {
        try {
            authFlow = JSON.parse(authFlowPayload);
        } catch {
            authFlow = null;
        }
    } else {
        authFlow = await decodeJwt(req.cookies.get('auth_flow')?.value);
        if (authFlow) {
            // Attach to headers for downstream use
            req.headers.set('x-auth-flow-payload', JSON.stringify(authFlow));
        }
    }

    const step = '/' + (authConst.stepToUrl(authFlow?.step) ?? '');

    if (route.startsWith(authConst.CREATE_ACCOUNT) && (
        !authFlow || authFlow?.flow_type !== authConst.FLOW_TYPE.SIGNUP ||
        (route === authConst.CREATE_ACCOUNT_PASSWORD && authFlow.step !== authConst.SIGNUP_STEPS.PASSWORD) ||
        (route === authConst.CREATE_ACCOUNT_OTP && authFlow.step !== authConst.SIGNUP_STEPS.OTP))
    ) {
        const url = `/${lng}/${authConst.CREATE_ACCOUNT}${step}`;
        return NextResponse.redirect(new URL(url, req.url));
    }
    if (route.startsWith(authConst.LOGIN) && (
        !authFlow || authFlow?.flow_type !== authConst.FLOW_TYPE.LOGIN ||
        (route === authConst.LOGIN_PASSWORD && authFlow.step !== authConst.LOGIN_STEPS.PASSWORD))
    ) {
        const url = `/${lng}/${authConst.LOGIN}${step}`;
        return NextResponse.redirect(new URL(url, req.url));
    }
}
