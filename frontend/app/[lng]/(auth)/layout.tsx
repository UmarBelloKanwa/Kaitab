// app/[lng]/auth/layout.tsx or wherever your layout lives
import * as React from 'react';
import { cookies } from 'next/headers';
import { ContactProvider } from '@context/auth/SignupContext';
import Layout from '@components/auth/AuthLayout';

export default async function AuthLayout({ children }: { children: React.ReactNode }) {
    const cookieStore = await cookies();
    const contact = cookieStore.get('contact')?.value ?? null;

    return (
        <ContactProvider initialContact={contact}>
            <Layout>
                {children}
            </Layout>
        </ContactProvider>
    );
}
