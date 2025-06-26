// app/[lng]/auth/layout.tsx
import * as React from 'react';
import decodeCookie from '@lib/features/auth/decodeCookie';
import { AuthFlowProvider } from '@app/context/auth/AuthFlowContext';
import Layout from '@components/auth/AuthLayout';

export default async function AuthLayout({ children }: { children: React.ReactNode }) {
    const authFlow = await decodeCookie();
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