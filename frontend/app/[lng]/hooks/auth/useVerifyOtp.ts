'use client';

import * as React from 'react';
import { useContact } from '@app/context/auth/AuthFlowContext';
import { resendSignupOtp, verifySignupOtp } from '@lib/features/auth/auth';
import { useRouter } from 'next/navigation';

export default function useVerifyOtp() {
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
            } catch (errors: any) {
                setErrors(errors);
            }
        }
    }

    const submitOtp = async () => {
        if (otpCode.length !== 6) {
            return;
        }
        setIsSubmitting(true);
        verifySignupOtp({ otp_code: otpCode })
            .then((res) => {
                router.push('/user-info');
                router.refresh();
            }).catch((err) => {
                setErrors(err);
            }).finally(() => {
                setIsSubmitting(false);
            });
    }

    React.useEffect(() => { submitOtp() }, [otpCode]);

    return {
        user: { contact },
        handleOtpChange,
        errors,
        handleResendOtp,
        isSubmitting,
        submitOtp
    }
};