'use client';

import * as React from 'react';
import { signup } from '@features/auth/auth';
import { useRouter } from 'next/navigation';
import { useContact } from '@app/context/auth/AuthFlowContext';

export default function usePasswordPage() {
    const { contact } = useContact();
    const router = useRouter();

    const main = { contact: '', password: '' };
    const [inputsData, setInputsData] = React.useState({
        ...main,
        contact: contact?.value,
        contact_type: contact?.type
    });

    const [errors, setErrors] = React.useState({ ...main, general: '' });

    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$/;

    const handleSetInputsData = (key: string, value: string) => {
        let newErrors = { ...errors };
        let newInputsData = { ...inputsData, [key]: value };

        if (key === 'password') {
            if (!passwordRegex.test(value)) {
                newErrors.password =
                    'Password must be minimum 8 characters and include uppercase, lowercase, number, and special character.';
            } else {
                newErrors.password = '';
            }
        }

        setInputsData(newInputsData);
        setErrors(newErrors);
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
