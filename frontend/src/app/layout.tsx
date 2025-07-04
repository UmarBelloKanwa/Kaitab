// app/[lng]/layout.tsx
import { AppRouterCacheProvider } from "@mui/material-nextjs/v15-appRouter";
import { Roboto } from "next/font/google";
import StoreProvider from "./StoreProvider";
import AppTheme from "@/theme/AppTheme";
import InitColorSchemeScript from '@mui/material/InitColorSchemeScript';
import { Metadata } from 'next';
import { NextIntlClientProvider } from 'next-intl'
import { getLocale } from 'next-intl/server';
import { ReactNode } from 'react';

const roboto = Roboto({
  weight: ["300", "400", "500", "700"],
  subsets: ["latin"],
  display: "swap",
  variable: "--font-roboto",
});


export const metadata: Metadata = {
  title: 'Kaitab',
  description: 'A social learning platform that combines education, community, and AI-powered insights to help you learn, connect, and grow.',
}

export default async function RootLayout({ children }: { children: ReactNode; }) {
  const locale = await getLocale()

  return (
    <html lang={locale} suppressHydrationWarning>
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
        <NextIntlClientProvider>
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
        </NextIntlClientProvider>
      </body>
    </html >
  );
}