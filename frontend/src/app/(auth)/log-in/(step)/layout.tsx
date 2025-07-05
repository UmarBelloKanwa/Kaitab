'use client';

import * as React from "react";
import SignupStepsLayout from "@app/(auth)/sign-up/(step)/layout";

export default function LoginStepLayout({ children }: { children: React.ReactNode; }) {
    return (
        <SignupStepsLayout>
            {children}
        </SignupStepsLayout>
    )
}