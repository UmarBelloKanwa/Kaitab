// app/[lng]/layout.tsx

import * as React from "react";
import { dir } from 'i18next';
import { languages } from '@i18n/settings';
import { getT } from '@i18n/index';
import { AppRouterCacheProvider } from "@mui/material-nextjs/v15-appRouter";
import { Roboto } from "next/font/google";
import StoreProvider from "./StoreProvider";
import AppTheme from "@theme/AppTheme";
import InitColorSchemeScript from '@mui/material/InitColorSchemeScript';


const roboto = Roboto({
  weight: ["300", "400", "500", "700"],
  subsets: ["latin"],
  display: "swap",
  variable: "--font-roboto",
});

export async function generateStaticParams() {
  return languages.map((lng) => ({ lng }));
}

export async function generateMetadata({ params }: { params: { lng: string } }) {
  const { lng } = await params;
  const { t } = await getT(lng);
  return {
    title: "Kaitab",
    description:
      'A playground to explore new Next.js 13/14/15 app directory features such as nested layouts, instant loading states, streaming, and component-level data fetching.',
  };
}

export default async function RootLayout({
  children,
  params
}: {
  children: React.ReactNode;
  params: Promise<{ lng: string; }>;
}) {
  const { lng } = await params;

  return (
    <html lang={lng} dir={dir(lng)} suppressHydrationWarning>
      <head>
        <title>Kaitab – Learn. Connect. Grow.</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <meta name="description" content="Kaitab is your social learning platform combining education, community, and AI-powered insights." />
        <meta name="keywords" content="learning, education, Kaitab, knowledge, social learning, AI, community" />
        <meta name="author" content="Kaitab Team" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta charSet="UTF-8" />
      </head>
      <body className={roboto.variable}>
        <InitColorSchemeScript attribute="class" />
        <AppRouterCacheProvider options={{ enableCssLayer: true }}>
          <AppTheme>
            <StoreProvider>
              <main>
                {children}
              </main>
            </StoreProvider>
          </AppTheme>
        </AppRouterCacheProvider>
      </body>
    </html>
  );
}