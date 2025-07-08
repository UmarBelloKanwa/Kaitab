'use client';

import * as React from 'react';
import { setNewPassword } from '@/lib/features/auth/auth';
import { useRouter } from 'next/navigation';
import { useContact } from '@context/auth/AuthFlowContext';
import { useTranslations } from 'next-intl';

export default function useResetNewPassword() {
    const authT = useTranslations('auth');
    const t = useTranslations("auth.resetPassword.resetPasswordStep");

    const { contact } = useContact();
    const router = useRouter();
    const [isDone, setIsDone] = React.useState(false);
    const main = { contact: '', password: '', confirm: '' };
    const [inputsData, setInputsData] = React.useState({
        ...main,
        contact: contact?.value,
        contact_type: contact?.type
    });

    const [errors, setErrors] = React.useState({ ...main, general: '' });
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$/;

    // Password rules for validation box
    const passwordRules = [
        { label: 'minLength', passed: inputsData.password.length >= 8 },
        { label: 'uppercase', passed: /[A-Z]/.test(inputsData.password) },
        { label: 'lowercase', passed: /[a-z]/.test(inputsData.password) },
        { label: 'digit', passed: /\d/.test(inputsData.password) },
        { label: 'specialChar', passed: /[\W_]/.test(inputsData.password) },
    ].map((obj) => ({ ...obj, label: authT(`passwordRules.${obj.label}`) }));

    const passwordValid = passwordRules.every(rule => rule.passed);
    const passwordRulesToShow = passwordRules.filter(rule => !rule.passed).slice(0, 1);

    // Enable confirm password only if password is valid
    const isConfirmEnabled = passwordValid && inputsData.password.length > 0;

    // Live validation for confirm password
    React.useEffect(() => {
        if (inputsData.confirm) {
            if (inputsData.password !== inputsData.confirm) {
                setErrors(prev => ({ ...prev, confirm: 'Passwords do not match.' }));
            } else {
                setErrors(prev => ({ ...prev, confirm: '' }));
            }
        } else {
            setErrors(prev => ({ ...prev, confirm: '' }));
        }
    }, [inputsData.password, inputsData.confirm]);

    const handleSetInputsData = (key: string, value: string) => {
        setInputsData(prev => ({ ...prev, [key]: value }));
        setErrors(prev => ({ ...prev, [key]: '', general: '' }));
    };

    const submitData = () => {
        setIsSubmitting(true);
        let newErrors = { ...main, general: '' };
        let hasError = false;

        if (!passwordValid) {
            newErrors.password = t("passwordNotMatch");
            hasError = true;
        }
        if (!inputsData.confirm) {
            newErrors.confirm = t("pleaseRe-enterPassword");
            hasError = true;
        } else if (inputsData.password !== inputsData.confirm) {
            newErrors.confirm = t("passwordNotMatch");
            hasError = true;
        }
        if (hasError) {
            setErrors(newErrors);
            setIsSubmitting(false);
            return;
        }

        setNewPassword({
            password: inputsData.password.trim(),
            confirm_password: inputsData.confirm.trim(),
        })
            .then((response) => {
                setIsDone(true);
                setErrors({ ...main, general: '' });
            })
            .catch((err) => {
                setErrors((pre) => ({ ...pre, ...err }));
            }).finally(() => {
                setIsSubmitting(false);
            });
    }

    const navigateToLogin = () => {
        router.push("/log-in");
        router.refresh();
    };

    return {
        inputsData,
        errors,
        handleSetInputsData,
        submitData,
        isSubmitting,
        passwordRules: passwordRulesToShow,
        isConfirmEnabled,
        passwordValid,
        isDone,
        contact,
        navigateToLogin,
        authT,
        t
    };
}
