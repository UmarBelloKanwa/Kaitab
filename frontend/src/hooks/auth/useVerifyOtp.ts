'use client';

import * as React from 'react';
import { useContact } from '@context/auth/AuthFlowContext';
import { resendSignupOtp, verifySignupOtp } from '@/lib/features/auth/auth';
import { useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';

export default function useVerifyOtp() {
    const authT = useTranslations('auth');
    const signupT = useTranslations("auth.signup");
    const { contact } = useContact();
    const router = useRouter();
    const [errors, setErrors] = React.useState({ otp: '', general: '' });
    const [otpCode, setOtpCode] = React.useState('');
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    const handleOtpChange = (value: string) => {
        setOtpCode(value);
    };

    const handleResendOtp = async () => {
        if (contact) {
            try {
                await resendSignupOtp();
                setOtpCode('');
                setErrors({ otp: '', general: '' });
            } catch (errors: unknown) {
                const err = errors as { otp: string; general: string };
                setErrors(err);
            }
        }
    }

    const submitOtp = React.useCallback(async () => {
        if (otpCode.length !== 6) {
            return;
        }
        setIsSubmitting(true);
        verifySignupOtp({ otp_code: otpCode })
            .then(() => {
                router.push('/user-info');
                router.refresh();
            }).catch((err) => {
                setErrors(err);
            }).finally(() => {
                setIsSubmitting(false);
            });
    }, [otpCode, router]);

    React.useEffect(() => { submitOtp() }, [submitOtp, otpCode]);

    return {
        user: { contact },
        handleOtpChange,
        errors,
        handleResendOtp,
        isSubmitting,
        submitOtp,
        authT,
        signupT
    }
};