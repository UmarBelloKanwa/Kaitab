// app/[lng]/auth/layout.tsx
import * as React from 'react';
import { getAuthFow } from '@lib/features/auth/auth-flow';
import { AuthFlowProvider } from '@app/context/auth/AuthFlowContext';
import Layout from '@components/auth/AuthLayout';
export default async function AuthLayout({ children }: { children: React.ReactNode }) {
    // Fetch the auth flow session from the server
    const jwtPayload = await getAuthFow();

    const authFlow = JSON.parse(JSON.stringify(jwtPayload)) || null;

    return (
        <AuthFlowProvider authFlow={authFlow}>
            <Layout>
                {children}
            </Layout>
        </AuthFlowProvider>
    );
}
