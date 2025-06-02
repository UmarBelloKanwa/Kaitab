'use client';

import * as React from 'react';
import PageLayout from "../create-account/layout";
import StepLayout from "../create-account/(step)/layout";

export default function VerifyOtpLayout({ children }: { children: React.ReactNode }) {
    return (
        <PageLayout>
            <StepLayout>
                {children}
            </StepLayout>
        </PageLayout>
    )
}