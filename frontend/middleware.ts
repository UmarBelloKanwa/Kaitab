import { NextRequest, NextResponse } from 'next/server';
import authFlowMiddleware from './middlewares/auth-flow.middleware';
import authSessionMiddleware from './middlewares/session-auth.middleware';

export const config = {
  matcher: [
    '/((?!api|_next/static|_next/image|images|assets|favicon.ico|sw.js|site.webmanifest).*)',
  ],
};

export default async function middleware(req: NextRequest) {

  const authenticated = await authSessionMiddleware(req);
  if (authenticated) {
    return authenticated;
  }

  const authFlow = await authFlowMiddleware(req);
  if (authFlow) {
    //return authFlow;
  }

  return NextResponse.next();
}
