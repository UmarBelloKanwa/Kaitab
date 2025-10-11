// app/[lng]/auth/layout.tsx
import * as React from 'react';
import decodeCookie from '@/lib/features/auth/decodeCookie';
import { AuthFlowProvider } from '@context/auth/AuthFlowContext';
import Layout from '@components/auth/AuthLayout';
// import type { Metadata, ResolvingMetadata } from 'next'

// type Props = {
//   params: { id: string }
//   searchParams: { [key: string]: string | string[] | undefined }
// }

export async function generateMetadata(
  // { params, searchParams }: Props,
  // parent: ResolvingMetadatas
) /*: Promise<Metadata>*/ {

  // Generate metadata based on the current route and search parameters
  return {
    title: "Login - Kaitab",
    description: "Login to your Kaitab account",
    keywords: [
      "login", "authentication", "Kaitab", "account", "auth", "sign in", "sign in to Kaitab",
      "create account", "sign up", "forgot password", "reset password"
    ],
    robots: { index: false, follow: false },
    alternates: {
      canonical: "/log-in",
    },
    openGraph: {
      title: "Login - Kaitab",
      description: "Login to your Kaitab account",
      url: "/log-in",
      type: "website",
    },
    twitter: {
      card: "summary_large_image",
      title: "Login - Kaitab",
      description: "Login to your Kaitab account",
    },
  }
}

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