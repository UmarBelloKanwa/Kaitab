'use client';

import * as React from 'react';

type Step = {
  previous: string;
  current: string;
};

type SignupSteps = {
  CONTACT: string;
  PASSWORD: string;
  OTP: string;
  USER_INFO: string;
};

type SignupContextType = {
  steps: SignupSteps;
  step: Step;
  handleSetStep: (newStep: string) => void;
  handleSetUser: (newUser: object) => void;
};

// Create context
export const SignupContext = React.createContext<SignupContextType | undefined>(undefined);

// Provider component
export const SignupProvider = ({ children }: { children: React.ReactNode }) => {
  const steps: SignupSteps = {
    CONTACT: 'CONTACT',
    PASSWORD: 'PASSWORD',
    OTP: 'OTP',
    USER_INFO: 'USER_INFO',
  };

  const [step, setStep] = React.useState<Step>({
    previous: '',
    current: steps.CONTACT
  });

  const handleSetStep = (newStep: string) => {
    setStep((prev) => ({
      previous: prev.current,
      current: newStep,
    }));
  };

  const [user, setUser] = React.useState({});

  const handleSetUser = (newUser: object) => {
    setUser(newUser);
  };

  return (
    <SignupContext.Provider value={{ steps, step, handleSetStep, handleSetUser }}>
      {children}
    </SignupContext.Provider>
  );
};

// Hook to use context
export const useSignupContext = () => {
  const context = React.useContext(SignupContext);
  if (!context) throw new Error('useSignupContext must be used within SignupProvider');
  return context;
};