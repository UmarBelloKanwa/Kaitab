import { NextRequest, NextResponse } from 'next/server';
import * as authConst from '@constants/auth-flow';
import { jwtVerify } from 'jose';


async function getAuthFlowFromCookie(cookie: string | undefined) {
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

export default async function authFlowMiddleware(req: NextRequest): Promise<NextResponse | void> {
    const { pathname } = req.nextUrl;
    const pathParts = pathname.split('/').filter(Boolean);
    const lng = pathParts[0] || 'en';
    const route = pathParts.slice(1).join('/');

    // Only run JWT verification for sign-up routes
    if (route.startsWith(authConst.CREATE_ACCOUNT) &&
        route !== authConst.CREATE_ACCOUNT
    ) {

        let authFlowPayload = req.headers.get('x-auth-flow-payload');
        let authFlow;
        if (authFlowPayload) {
            try {
                authFlow = JSON.parse(authFlowPayload);
            } catch {
                authFlow = null;
            }
        } else {
            authFlow = await getAuthFlowFromCookie(req.cookies.get('auth_flow')?.value);
            if (authFlow) {
                // Attach to headers for downstream use
                req.headers.set('x-auth-flow-payload', JSON.stringify(authFlow));
            }
        }
        if (
            !authFlow ||
            (authFlow?.flow_type !== authConst.FLOW_TYPE.SIGNUP) ||
            (route === authConst.CREATE_ACCOUNT_PASSWORD && authFlow.step !== authConst.SIGNUP_STEPS.PASSWORD) ||
            (route === authConst.CREATE_ACCOUNT_OTP && authFlow.step !== authConst.SIGNUP_STEPS.OTP) ||
            (route === authConst.CREATE_ACCOUNT_USER_INFO && authFlow.step !== authConst.SIGNUP_STEPS.USER_INFO)
        ) {
            const step = '/' + (authConst.stepToUrl(authFlow?.step) ?? '');
            const url = `/${lng}/${authConst.CREATE_ACCOUNT}${step}`;
            return NextResponse.redirect(new URL(url, req.url));
        }
    }
}
