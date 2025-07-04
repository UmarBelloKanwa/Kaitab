'use client';

import * as React from "react";
import { login } from '@/lib/features/auth/auth';
import { useRouter } from 'next/navigation';
import { useContact } from '@context/auth/AuthFlowContext';

export default function useLoginPassword() {
    const { contact } = useContact();
    const router = useRouter();
    const [password, setPassword] = React.useState("");
    const [errors, setErrors] = React.useState({ general: "", password: "" });
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    const handleSetPassword = (value: string) => {
        if (!(password.length > 3)) {
            setErrors((prev) => ({ ...prev, password: "Invalid password" }))
        } else {
            setErrors((prev) => ({ ...prev, password: "" }));
        }
        setPassword(value);
    }

    const submitPassword = () => {
        if (!(password.length > 3)) {
            setErrors((prev) => ({ ...prev, password: "Invalid password" }));
            return;
        }
        setIsSubmitting(true);
        login({ password })
            .then((res) => { router.refresh() })
            .catch((err) => { setErrors(err) })
            .finally(() => setIsSubmitting(false));
    }

    return {
        contact,
        handleSetPassword,
        submitPassword,
        errors,
        password,
        isSubmitting
    }
}