'use client';

import * as React from 'react';
import { useContact } from '@app/context/auth/AuthFlowContext';
import { resendSignupOtp } from '@lib/features/auth/auth';

export default function useVerifyOtp() {
    const { contact } = useContact();
    const [errors, setErrors] = React.useState({ otp: '', general: '' });
    const [otpCode, setOtpCode] = React.useState('');

    const handleOtpChange = (value: string) => {
        setOtpCode(value);
    };

    const handleResendOtp = async () => {
        if (contact) {
            try {
                await resendSignupOtp({ contact });
                setOtpCode('');
                setErrors({ otp: '', general: '' });
            } catch (errors: any) {
                console.log(errors);
                // Handle errors from the resend OTP request
                if (
                    errors?.response?.data
                ) {
                    setErrors({
                        otp: '',
                        general: errors.response.data.error.message || 'Failed to resend OTP. Please try again.',
                    });
                } else {
                    setErrors({
                        otp: '',
                        general: 'An unexpected error occurred. Please try again later.',
                    });
                }
            }
        }
    }

    React.useEffect(() => {
        if (otpCode.length === 6) {
            // Here you would typically submit the OTP code to your backend for verification
            // For example:
            // verifyOtp({ contact, otp: otpCode }).then(response => {
            //     // Handle successful verification
            // }).catch(error => {
            //     // Handle error
            // });
        }
    }, [otpCode, contact]);

    return {
        user: { contact },
        handleOtpChange,
        errors,
        handleResendOtp,
    }
};