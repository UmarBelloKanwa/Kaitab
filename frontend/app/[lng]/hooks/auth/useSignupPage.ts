'use client';

import * as React from 'react';
import { useRouter } from 'next/navigation';
import { useContact } from '@context/auth/SignupContext';

export default function useSignupPage() {
    const { setContact } = useContact();

    const router = useRouter();
    const main = { contact: '' };
    const [inputsData, setInputsData] = React.useState({ ...main, contact_type: '' });
    const [errors, setErrors] = React.useState({ ...main });

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const phoneRegex = /^\+?\s*(?:\d\s*){10,15}\s*$/;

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

        setInputsData(newInputsData);
        setErrors(newErrors);
    };
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    const submitContact = () => {
        setIsSubmitting(true);
        if (inputsData.contact_type === '') {
            setTimeout(() => {
                setErrors((prev) => ({ ...prev, contact: 'Please enter a valid email or phone number.' }));
                setIsSubmitting(false);
            }, 500);
            return;
        }

        Promise.resolve(setContact(inputsData.contact))
            .then(() => {
                // Wait a moment to ensure cookie is set in browser (optional)
                return new Promise((resolve) => setTimeout(resolve, 100));
            })
            .then(() => {
                router.push('/create-account/password');
            })
            .catch((error) => {
                setErrors((prev) => ({
                    ...prev,
                    general: 'Failed, Please try again.',
                }));
            })
            .finally(() => {
                setIsSubmitting(false);
            });

        return;
    }

    return {
        inputsData,
        errors,
        handleSetInputsData,
        submitContact,
        isSubmitting,
    };
}
