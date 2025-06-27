'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Alert from '@components/auth/ErrAlert';
import Button from '@mui/material/Button';
import Typography from '@mui/material/Typography';
import OtpInput from '@components/auth/OtpInput';
import { Card, Stack } from '@components/auth/StyledContainers';
import useVerifyOtp from '@hooks/auth/useVerifyOtp';
import FormControl from '@mui/material/FormControl';
import FormHelperText from '@mui/material/FormHelperText';

export default function VerifyOtpPage() {
    const { user, handleOtpChange, errors, handleResendOtp, isSubmitting, submitOtp } = useVerifyOtp();

    return (
        <Stack sx={{
            height: 'fit-content', m: 'auto', opacity: isSubmitting ? 0.5 : 1,
            pointerEvents: isSubmitting ? 'none' : 'auto',
            transition: 'opacity 0.4s ease-in-out',
        }}>
            <Card variant="outlined" sx={{ display: 'flex', alignItems: 'center', flexDirection: 'column' }} >
                <Typography
                    component="h1"
                    variant="h3"
                    sx={{ width: '100%' }}
                >
                    Check your inbox
                </Typography>
                {(errors?.general) && (
                    <Alert severity="error" sx={{ textAlign: 'left' }}> {errors?.general} </Alert>
                )}
                <Box
                    component="form"
                    color="text.secondary"
                    sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 1 }, }}
                >
                    <div style={{ textAlign: "center", paddingBottom: 10 }}> Enter the verfication codes we just sent <br /> {user.contact?.value} </div>

                    <OtpInput onChange={handleOtpChange} />
                    {!!errors.otp && (
                        <FormControl error={!!errors.otp}>
                            <FormHelperText sx={{ pl: 0.5, mt: 0 }}> {errors.otp} </FormHelperText>
                        </FormControl>
                    )}

                    <Button variant="text" sx={{ width: 'fit-content' }} onClick={handleResendOtp}> Resend Code </Button>

                    <Button
                        type="submit"
                        variant="contained"
                        loading={isSubmitting}
                        loadingPosition="end"
                        sx={{
                            width: "50%",
                            margin: "auto",
                            borderRadius: 2,
                            mt: 3
                        }}
                        onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                            e.preventDefault();
                            submitOtp();
                        }}
                    >
                        Continue
                    </Button>
                </Box>
            </Card>
        </Stack >
    );
}