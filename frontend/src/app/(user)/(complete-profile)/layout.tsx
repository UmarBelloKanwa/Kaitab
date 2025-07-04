'use client';

import * as React from 'react';
import SignupLayout from "@(auth)/sign-up/layout";
import AuthUILayout from "@components/auth/AuthLayout";
import AuthStepLayout from "@(auth)/sign-up/(step)/layout";

export default function UserInfoLayout({ children }: { children: React.ReactNode }) {
    return (
        <AuthUILayout>
            <SignupLayout>
                <AuthStepLayout>
                    {children}
                </AuthStepLayout>
            </SignupLayout>
        </AuthUILayout>
    );
};