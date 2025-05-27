'use client';

import * as React from 'react';
import { useSignupContext } from '../../context/auth/SignupContext';
import { signup } from '@features/auth/auth';

export default function useSignupForm() {
    const { step, handleSetStep, steps, handleSetUser } = useSignupContext();
    const main = { contact: '', password: '' };
    const [inputsData, setInputsData] = React.useState({ ...main, contact_type: '' });
    const [errors, setErrors] = React.useState({ ...main, body: '' });

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const phoneRegex = /^\+?\s*(?:\d\s*){10,15}\s*$/;
    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{12,16}$/;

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
                    'Password must be 12–16 characters and include uppercase, lowercase, number, and special character.';
            } else {
                newErrors.password = '';
            }
        }

        setInputsData(newInputsData);
        setErrors(newErrors);
    };
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    const passwordRules = [
        { label: '12–16 characters', passed: inputsData.password.length >= 12 && inputsData.password.length <= 16, },
        { label: 'At least one uppercase letter', passed: /[A-Z]/.test(inputsData.password), },
        { label: 'At least one lowercase letter', passed: /[a-z]/.test(inputsData.password), },
        { label: 'At least one digit', passed: /\d/.test(inputsData.password), },
        { label: 'At least one special character', passed: /[@$!%*#?&]/.test(inputsData.password), },
    ].filter((rule) => !rule.passed).slice(0, 1);

    const submit /* According to user step */ = () => {
        setIsSubmitting(true);
        if (step.current === steps.CONTACT) {
            if (inputsData.contact_type === '') {
                setTimeout(() => {
                    setErrors((prev) => ({ ...prev, contact: 'Please enter a valid email or phone number.' }));
                    setIsSubmitting(false);
                }, 500);
                return;
            }

            setTimeout(() => {
                handleSetStep(steps.PASSWORD);
                setIsSubmitting(false);
            }, 2000);
            return;
        }
        if (step.previous === steps.CONTACT && step.current === steps.PASSWORD) {
            // Simulate final submission
            setTimeout(() => {
                setIsSubmitting(false);
                if (!passwordRegex.test(inputsData.password)) {
                    return;
                }

                signup({
                    contact: inputsData.contact,
                    password: inputsData.password,
                })
                    .then((response) => {
                        handleSetUser(response.data);
                        handleSetStep(steps.OTP);
                    })
                    .catch((error) => {
                        console.error('Signup error:', error);
                        setErrors((prev) => ({ ...prev, contact: 'Signup failed. Please try again.' }));
                    });

                handleSetStep(steps.OTP);
                setIsSubmitting(false);
            }, 2000);
        }
    };

    return {
        inputsData,
        errors,
        handleSetInputsData,
        step,
        steps,
        handleSetStep,
        submit,
        isSubmitting,
        passwordRules,
    };
}
