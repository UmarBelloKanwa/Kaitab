'use client';

import * as React from 'react';
import { useRouter } from 'next/navigation';
import { submitUserContact } from '@/lib/features/auth/auth';
import { useTranslations } from 'next-intl';

export default function useSignupPage() {
    const authT = useTranslations('auth');
    const signupT = useTranslations("auth.signup");

    const router = useRouter();
    const main = { contact: '' };
    const [inputsData, setInputsData] = React.useState({ ...main, contact_type: '' });
    const [errors, setErrors] = React.useState({ ...main, general: "" });

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const phoneRegex = /^\+?\s*(?:\d\s*){10,15}\s*$/;

    const handleSetInputsData = (key: string, value: string) => {
        const newErrors = { ...errors };
        const newInputsData = { ...inputsData, [key]: value };

        if (key === 'contact') {
            if (emailRegex.test(value)) {
                newInputsData.contact_type = 'email';
                newErrors.contact = '';
            } else if (phoneRegex.test(value)) {
                newInputsData.contact_type = 'phone';
                newErrors.contact = '';
            } else {
                newErrors.contact = authT("errorMessage.invalidContact");
                newInputsData.contact_type = '';
            }
        }

        setInputsData(newInputsData);
        setErrors(newErrors);
    };
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    const submitContact = async () => {
        setIsSubmitting(true);
        if (inputsData.contact_type === '') {
            setErrors((prev) => ({ ...prev, contact: authT("errorMessage.invalidContact") }));
            setIsSubmitting(false);
            return;
        }

        submitUserContact(inputsData).then(() => {
            setErrors({ ...main, general: "" });
            router.push('/sign-up/password');
            router.refresh();
        }).catch((err) => {
            setErrors((pre) => ({ ...pre, ...err }));
        }).finally(() => {
            setIsSubmitting(false);
            setInterval(() => { setErrors((pre) => ({ ...pre, general: "" })) }, 5 * 1000);
        });
    }

    return {
        inputsData,
        errors,
        handleSetInputsData,
        submitContact,
        isSubmitting,
        authT,
        signupT
    };
}
