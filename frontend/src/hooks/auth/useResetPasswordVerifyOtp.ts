"use client";

import * as React from "react";
import { useContact } from '@context/auth/AuthFlowContext';
import { resendResetPasswordOtp, verifyResetPasswordOtp } from '@/lib/features/auth/auth';
import { useRouter } from 'next/navigation';

export default function useResetPasswordVerifyOtp() {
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
                await resendResetPasswordOtp();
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
        verifyResetPasswordOtp({ otp_code: otpCode })
            .then(() => {
                router.push('/reset-password/set-password');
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
        submitOtp
    }
};