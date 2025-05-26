'use client';

import { SignupProvider } from '../../context/auth/SignupContext';

export default function SignupLayout({ children }: { children: React.ReactNode }) {
    return (
        <SignupProvider>
            {children}
        </SignupProvider>
    );
}