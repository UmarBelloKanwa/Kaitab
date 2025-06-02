'use client';

import * as React from 'react';
import { useRouter } from 'next/navigation';

export default function useSignupPage() {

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
