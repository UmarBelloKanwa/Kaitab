'use client';

import * as React from "react";
import { login } from '@features/auth/auth';
import { useRouter } from 'next/navigation';
import { useContact } from '@app/context/auth/AuthFlowContext';

export default function useLoginPassword() {
    const { contact } = useContact();
    const router = useRouter();
    const [password, setPassword] = React.useState("");
    const [errors, setErrors] = React.useState({ general: "", password: "" });
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$/;
    const handleSetPassword = (value: string) => {
        setPassword(value);
        if (!passwordRegex.test(value)) {
            setErrors((prev) => ({ ...prev, password: "Invalid password" }))
        }
    }

    const submitPassword = () => {
        if (!passwordRegex.test(password)) {
            setErrors((prev) => ({ ...prev, password: "Invalid password" }));
            return;
        }
        setIsSubmitting(true);
        login({ password })
            .then((res) => { })
            .catch((err) => { setErrors(err) })
            .finally(() => setIsSubmitting(false));
    }

    return {
        contact,
        handleSetPassword,
        submitPassword
    }
}