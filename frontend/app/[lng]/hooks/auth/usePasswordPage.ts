'use client';

import * as React from 'react';
import { signup } from '@features/auth/auth';
import { useRouter } from 'next/navigation';
import { useContact } from '@app/context/auth/AuthFlowContext';

export default function usePasswordPage() {
    const { contact } = useContact();
    const router = useRouter();
    const main = { contact: '', password: '' };
    const [inputsData, setInputsData] = React.useState({ ...main, contact, contact_type: '' });
    const [errors, setErrors] = React.useState({ ...main, general: '' });

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const phoneRegex = /^\+?\s*(?:\d\s*){10,15}\s*$/;
    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$/;

    const handleSetInputsData = (key: string, value: string) => {
        let newErrors = { ...errors };
        let newInputsData = { ...inputsData, [key]: value };

        if (key === 'contact') {
            if (emailRegex.test(value)) {
                newInputsData.contact_type = 'email';
                newErrors.contact = '';
            } else if (phoneRegex.test(value)) {
                newInputsData.contact_type = 'phone';
                newErrors.contact = '';
            } else {
                newErrors.contact = 'Enter a valid email or phone number.';
                newInputsData.contact_type = '';
            }
        }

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

    React.useEffect(() => {
        if (!contact) {
            router.push('/create-account');
            return
        }
        handleSetInputsData('contact', contact.trim());
    }, []);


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
            contact: (inputsData?.contact ?? '').trim(),
            password: inputsData.password.trim(),
        })
            .then((response) => {
                setErrors({ ...main, general: '' });
                router.push('/verify-otp');
            })
            .catch((error: any) => {
                interface FieldError {
                    field: string;
                    message: string;
                }

                interface ApiError {
                    error: {
                        code: number;
                        message: string;
                        errors: FieldError[];
                    };
                }

                const errData = (error?.response?.data as ApiError)?.error;

                const fieldErrors = errData?.errors || [];

                const formattedErrors: Record<string, string> = fieldErrors.reduce((acc, err) => {
                    acc[err.field] = err.message;
                    return acc;
                }, {} as Record<string, string>);

                let generalMessage = formattedErrors?.body || errData?.message || "Something went wrong. Please try again.";
                if (fieldErrors.length > 0) {
                    generalMessage = '';
                }
                const errs = {
                    general: generalMessage,
                    contact: formattedErrors?.contact || '',
                    password: formattedErrors?.password || '',
                };
                setErrors(errs);
                //console.log(errData)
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
