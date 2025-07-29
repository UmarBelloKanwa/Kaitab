'use client';

import { createContext, useContext } from 'react';

type AuthFlowContextType = {
  contact: { value: string, type: 'email' | 'phone' } | null;
};

const AuthFlowContext = createContext<AuthFlowContextType | undefined>(undefined);

export const AuthFlowProvider = ({
  children,
  contact = null
}: {
  children: React.ReactNode;
  contact?: { value: string, type: 'email' | 'phone' } | null;
}) => {

  return (
    <AuthFlowContext.Provider value={{ contact }}>
      {children}
    </AuthFlowContext.Provider>
  );
};

export const useContact = (): AuthFlowContextType => {
  const context = useContext(AuthFlowContext);
  if (!context) throw new Error('An unexpected internal error occured');
  return context;
};
