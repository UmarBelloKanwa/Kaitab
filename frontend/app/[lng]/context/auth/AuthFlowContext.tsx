'use client';

import { createContext, useContext, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import {
  AuthFlow,
} from '@constants/authFlow';

type AuthFlowContextType = {
  authFlow: AuthFlow | null;
};

const AuthFlowContext = createContext<AuthFlowContextType | undefined>(undefined);

export const AuthFlowProvider = ({
  children,
  authFlow = null,
}: {
  children: React.ReactNode;
  authFlow?: AuthFlow | null;
}) => {

  const router = useRouter();

  useEffect(() => {
    if (!authFlow || !authFlow.contact) {
      router.push('/create-account'); // fallback route
    }
  }, [authFlow, router]);

  return (
    <AuthFlowContext.Provider value={{ authFlow }}>
      {children}
    </AuthFlowContext.Provider>
  );
};

export const useAuthFlow = (): AuthFlowContextType => {
  const context = useContext(AuthFlowContext);
  if (!context) throw new Error('useAuthFlow must be used within an AuthFlowProvider');
  return context;
};
