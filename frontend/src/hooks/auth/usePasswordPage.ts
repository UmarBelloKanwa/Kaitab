'use client';

import * as React from 'react';
import { signup } from '@/lib/features/auth/auth';
import { useRouter } from 'next/navigation';
import { useContact } from '@context/auth/AuthFlowContext';

export default function usePasswordPage() {
    const { contact } = useContact();
    const router = useRouter();

    const main = { contact: '', password: '' };
    const [inputsData, setInputsData] = React.useState({
        ...main,
        contact: contact?.value,
        contact_type: contact?.type
    });
    React.useEffect(() => {
        router.prefetch("/sign-up/verify-otp");
    }, []);

    const [errors, setErrors] = React.useState({ ...main, general: '' });

    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$/;

    const handleSetInputsData = (key: string, value: string) => {
        let newInputsData = { ...inputsData, [key]: value };
        setInputsData(newInputsData);
    };
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    const passwordRules = [
        { label: 'At least 8 characters', passed: inputsData.password.length >= 8 },
        { label: 'At least one uppercase letter', passed: /[A-Z]/.test(inputsData.password) },
        { label: 'At least one lowercase letter', passed: /[a-z]/.test(inputsData.password) },
        { label: 'At least one digit', passed: /\d/.test(inputsData.password) },
        { label: 'At least one special character', passed: /[\W_]/.test(inputsData.password) },
    ].filter((rule) => !rule.passed).slice(0, 1);

    const submitData = () => {
        setIsSubmitting(true);
        // Simulate final submission
        if (!passwordRegex.test(inputsData.password)) {
            handleSetInputsData('password', inputsData.password);
            setIsSubmitting(false);
            return;
        }
        setIsSubmitting(true);

        signup({
            password: inputsData.password.trim(),
        })
            .then((response) => {
                setErrors({ ...main, general: '' });
                router.push('/sign-up/verify-otp');
                router.refresh();
            })
            .catch((err) => {
                setErrors((pre) => ({ ...pre, ...err }));
            }).finally(() => {
                setIsSubmitting(false);
            });
    }

    return {
        inputsData,
        errors,
        handleSetInputsData,
        submitData,
        isSubmitting,
        passwordRules,
        router,
    };
}
