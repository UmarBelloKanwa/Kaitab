'use client';

import * as React from "react";
import SignupLayout from "../sign-up/layout";

export default function LoginLayout({ children }: { children: React.ReactNode; }) {
    return (
        <SignupLayout> {children} </SignupLayout>
    );
}