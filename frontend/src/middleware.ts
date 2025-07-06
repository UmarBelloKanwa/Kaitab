import { NextResponse, NextRequest } from 'next/server';
import { COOKIE_NAME } from "./i18n/config";
import acceptLanguage from 'accept-language';
import authFlowMiddleware from './middlewares/auth-flow.middleware';
import authSessionMiddleware from './middlewares/session-auth.middleware';


export const config = {
  // Avoid matching for static files, API routes, etc.
  matcher: [
    '/((?!api|_next/static|_next/image|images|assets|favicon.ico|sw.js|site.webmanifest).*)',
  ],
};

export default async function middleware(req: NextRequest) {
  // Ignore paths with "icon" or "chrome"
  if (req.nextUrl.pathname.includes('icon') || req.nextUrl.pathname.includes('chrome')) return NextResponse.next();

  let lng: string | undefined;
  // Try to get language from cookie
  if (req.cookies.has(COOKIE_NAME)) lng = acceptLanguage.get(req.cookies.get(COOKIE_NAME)?.value) ?? undefined;
  // If no cookie, check the Accept-Language header
  if (!lng) lng = acceptLanguage.get(req.headers.get('Accept-Language') || '') ?? undefined;
  console.log(`Language detected: ${lng}`);

  // For session auth
  const authSessionResult = await authSessionMiddleware(req);
  if (authSessionResult) {
    //return authSessionResult;
  }
  // For auth flow 
  const authFlowResult = await authFlowMiddleware(req);
  if (authFlowResult) {
    return authFlowResult;
  }

  return NextResponse.next();
}