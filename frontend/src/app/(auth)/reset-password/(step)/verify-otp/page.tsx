'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Alert from '@components/auth/ErrAlert';
import Button from '@mui/material/Button';
import Typography from '@mui/material/Typography';
import OtpInput from '@components/auth/OtpInput';
import { Card, Stack } from '@components/auth/StyledContainers';
import FormControl from '@mui/material/FormControl';
import FormHelperText from '@mui/material/FormHelperText';
import AccountCircle from "@mui/icons-material/AccountCircle";
import Chip from '@mui/material/Chip';
import useVerifyOtp from '@hooks/auth/useResetPasswordVerifyOtp';
import { useTranslations } from 'next-intl';

export default function VerifyOtpPage() {
    const authT = useTranslations("auth");
    const t = useTranslations("auth.resetPassword");
    const { user, handleOtpChange, errors, handleResendOtp, isSubmitting, submitOtp } = useVerifyOtp();

    const [timer, setTimer] = React.useState(180); // 3 minutes in seconds
    const timerRef = React.useRef<NodeJS.Timeout | null>(null);

    React.useEffect(() => {
        if (timer === 0 && timerRef.current) {
            clearInterval(timerRef.current);
            timerRef.current = null;
            return;
        }
        if (timer > 0 && !timerRef.current) {
            timerRef.current = setInterval(() => {
                setTimer((prev) => prev - 1);
            }, 1000);
        }
        return () => {
            if (timerRef.current && timer === 0) {
                clearInterval(timerRef.current);
                timerRef.current = null;
            }
        };
    }, [timer]);

    const handleResend = async () => {
        await handleResendOtp();
        setTimer(180); // reset timer
    };

    const formatTime = (seconds: number) => {
        const m = Math.floor(seconds / 60).toString().padStart(2, '0');
        const s = (seconds % 60).toString().padStart(2, '0');
        return `${m}:${s}`;
    };

    return (
        <Stack sx={{
            height: 'fit-content', m: 'auto',
            opacity: isSubmitting ? 0.5 : 1,
            pointerEvents: isSubmitting ? 'none' : 'auto',
            transition: 'opacity 0.4s ease-in-out',
        }}>
            <Card variant="outlined" sx={{ display: 'flex', alignItems: 'center', flexDirection: 'column' }} >
                <div
                    style={{
                        display: "flex",
                        flexDirection: "column",
                        alignItems: "center",
                        justifyContent: "center",
                        marginBottom: "0.5em",
                        marginTop: "-1em"
                    }}
                >
                    <AccountCircle
                        sx={(theme) => ({
                            width: "100%",
                            height: {
                                sm: "120px",
                                xs: "150px",
                            },
                            mb: 1,
                            color: theme.palette.primary.main
                        })}
                    />

                    <Box
                        sx={{
                            display: 'flex',
                            alignItems: 'center',
                            border: '1px solid',
                            borderColor: 'divider',
                            borderRadius: 3,
                            color: 'text.secondary',
                        }}
                    >
                        <Chip label={user?.contact?.value} size="medium" sx={{
                            borderRadius: 10,
                            paddingLeft: 1,
                            paddingRight: 1
                        }} />
                    </Box>
                </div>
                <Typography
                    component="h1"
                    variant="h4"
                    sx={{ width: '100%', mt: 0.5, mb: 1 }}
                >
                    {authT("signup.verifyOtpStep.title")}
                </Typography>

                {(errors?.general) && (
                    <Alert severity="error" sx={{ textAlign: 'left' }}> {errors?.general} </Alert>
                )}
                <Box
                    component="form"
                    color="text.secondary"
                    sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 0 }, }}
                >
                    <div style={{ textAlign: "center", paddingBottom: 10 }}> {t("enterWhatWeSent")} </div>

                    <OtpInput onChange={handleOtpChange} />
                    {!!errors.otp && (
                        <FormControl error={!!errors.otp}>
                            <FormHelperText sx={{ pl: 0.5, mt: 0 }}> {errors.otp} </FormHelperText>
                        </FormControl>
                    )}


                    {/* Timer display */}
                    <Typography variant="body2" color="text.secondary" sx={{ textAlign: 'center', mb: 0 }}>
                        {timer > 0
                            ? `${authT("youCanRequest")} ${formatTime(timer)}`
                            : authT("didnotReceived")
                        }
                    </Typography>

                    <Button
                        variant="text"
                        sx={{ width: 'fit-content', mt: -1 }}
                        onClick={handleResend}
                        disabled={timer > 0}
                    >
                        {authT("resendCode")}
                    </Button>

                    <Button
                        type="submit"
                        variant="contained"
                        loadingPosition="end"
                        disabled={!user?.contact?.value}
                        sx={{
                            width: "50%",
                            margin: "auto",
                            borderRadius: 2,
                            mt: 3
                        }}
                        color="secondary"
                        onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                            e.preventDefault();
                            submitOtp();
                        }}
                    >
                        {authT("continueButton")}
                    </Button>
                </Box>
            </Card>
        </Stack >
    );
};