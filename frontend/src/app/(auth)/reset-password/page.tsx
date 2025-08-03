'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Typography from '@mui/material/Typography';
import Link from '@mui/material/Link';
import AccountCircle from "@mui/icons-material/AccountCircle";
import Chip from '@mui/material/Chip';
import { Card, Stack } from '@components/auth/StyledContainers';
import { useContact } from '@context/auth/AuthFlowContext';
import { requestResetPassword } from "@/lib/features/auth/auth";
import Alert from "@components/auth/ErrAlert";
import { useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';

export default function RequestResetPasswordPage() {
    const authT = useTranslations("auth");
    const t = useTranslations("auth.resetPassword");

    const router = useRouter();
    const { contact } = useContact();
    const [errors, setErrors] = React.useState({ general: "" });
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    React.useEffect(() => {
        router.prefetch("/reset-password/verify-otp");
    }, [router]);

    const reqResetPassword = () => {
        if (!contact?.value) {
            return; // Stopped
        }
        setIsSubmitting(true);
        requestResetPassword()
            .then(() => {
                setErrors({ general: "" });
                router.push("/reset-password/verify-otp");
                router.refresh();
            })
            .catch((err) => { setErrors(err); })
            .finally(() => { setIsSubmitting(false); });
    };
    return (
        <Stack sx={{
            p: 0, width: "100%", m: { xs: 0, sm: "auto", md: "auto" },
            transition: 'opacity 0.4s ease-in-out',
            mt: 0
        }}>
            <Card variant="outlined" sx={{ m: 0, p: 0, pt: 0, width: "100%" }}>
                <Box
                    sx={{ display: "flex", width: { xs: "97%", sm: "85%", md: "85%" }, flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 1 }, pt: 0 }}
                >
                    <div
                        style={{
                            display: "flex",
                            flexDirection: "column",
                            alignItems: "center",
                            justifyContent: "center",
                            marginBottom: "0.5em"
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
                            <Chip label={contact?.value} size="medium" sx={{
                                borderRadius: 10,
                                paddingLeft: 1,
                                paddingRight: 1
                            }} />
                        </Box>
                    </div>

                    <Typography
                        component="h1"
                        variant="h4"
                        sx={{ width: '100%' }}
                    >
                        {t("title")}
                    </Typography>

                    <Typography variant='subtitle2'> {t("clickToReset")} </Typography>
                    {(errors?.general) && (
                        <Alert severity="error"> {errors?.general} </Alert>
                    )}
                    <Button
                        type="submit"
                        variant="contained"
                        fullWidth
                        disabled={!contact?.value}
                        loading={isSubmitting}
                        loadingPosition="end"
                        color='secondary'
                        sx={{
                            width: "65%",
                            margin: "auto",
                            borderRadius: 2,
                            mt: 1
                        }}
                        onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                            e.preventDefault();
                            reqResetPassword();
                        }}
                    >
                        {authT("continueButton")}
                    </Button>

                    <Typography sx={{ textAlign: 'center', mt: 1, mb: 2 }}>
                        <Link
                            href="/log-in"
                            variant="body2"
                            sx={{ alignSelf: 'center' }}
                        >
                            {t("backToLogin")}
                        </Link>
                    </Typography>
                </Box>
            </Card>
        </Stack >
    );
}
