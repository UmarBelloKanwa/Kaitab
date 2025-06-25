// app/[lng]/auth/layout.tsx
import * as React from 'react';
import { getAuthFow } from '@lib/features/auth/auth-flow';
import { AuthFlowProvider } from '@app/context/auth/AuthFlowContext';
import Layout from '@components/auth/AuthLayout';
import { headers } from "next/headers";
import { redirect } from "next/navigation";
import * as authConst from '@constants/auth-flow';
import { stepToUrl } from '@constants/auth-flow';

export default async function AuthLayout({ children }: { children: React.ReactNode }) {
    const headersList = await headers();
    const host = headersList.get('host');
    const proto = headersList.get('x-forwarded-proto') ?? process.env.NODE_ENV === "development" ? 'http' : 'https';
    const pathname = headersList.get('x-pathname') ?? '';
    let fullUrl = headersList.get('x-url');
    fullUrl ??= `${proto}://${host}:${pathname}`;
    const url = new URL(fullUrl);
    const pathParts = url.pathname.split('/').filter(Boolean);
    const lng = pathParts[0] || 'en';
    const route = pathParts.slice(1).join('/');
    const authFlow = await getAuthFow();
    // console.log(authFlow);

    if (
        ( // To ensure that authFlow cookies existed 
            authFlow &&
            route.includes(authConst.CREATE_ACCOUNT)
        ) || (  // To ensure that auth flow type is for SIGNUP steps
            route.includes(authConst.CREATE_ACCOUNT) &&
            authFlow?.flow_type === authConst.FLOW_TYPE.SIGNUP
        )
    ) {
        if (
            ( // For password step
                route === authConst.CREATE_ACCOUNT_PASSWORD &&
                authFlow.step !== authConst.SIGNUP_STEPS.PASSWORD
            ) ||
            ( // For verify otp step
                route === authConst.CREATE_ACCOUNT_OTP &&
                authFlow.step !== authConst.SIGNUP_STEPS.OTP
            ) ||
            ( // For user info step
                route === authConst.CREATE_ACCOUNT_USER_INFO &&
                authFlow.step !== authConst.SIGNUP_STEPS.USER_INFO
            )
        ) {
            const step = '/' + (stepToUrl(authFlow.step) ?? '');
            const url = `/${lng}/${authConst.CREATE_ACCOUNT}${step}`;
            // redirect(url);
        }
    } else {
        // To ensure that redirecting not occured for create account page
        // if (route !== authConst.CREATE_ACCOUNT && route.includes(authConst.CREATE_ACCOUNT)) { redirect(`/${lng}/${authConst.CREATE_ACCOUNT}`); }
    }

    const value: string = authFlow?.contact;
    const contact = { value, type: value?.includes('@') ? 'email' : 'phone' } as {
        value: string,
        type: 'email' | 'phone'
    }

    return (
        <AuthFlowProvider contact={contact}>
            <Layout>
                {children}
            </Layout>
        </AuthFlowProvider>
    );
}