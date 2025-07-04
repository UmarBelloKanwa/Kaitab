'use client';

import * as React from 'react';
import SignupLayout from "@(auth)/sign-up/layout";
import AuthStepLayout from "@(auth)/sign-up/(step)/layout";

export default function ResetPasswordLayout({ children }: { children: React.ReactNode }) {
    return (
        <SignupLayout>
            <AuthStepLayout>
                {children}
            </AuthStepLayout>
        </SignupLayout>
    );
};