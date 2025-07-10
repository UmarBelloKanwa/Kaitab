'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Typography from '@mui/material/Typography';
import PasswordField from '@components/auth/PasswordField';
import Link from '@mui/material/Link';
import AccountCircle from "@mui/icons-material/AccountCircle";
import Chip from '@mui/material/Chip';
import { Card, Stack } from '@components/auth/StyledContainers';
import NextLink from 'next/link';
import useLoginPassword from '@hooks/auth/UseLoginPassword';
import Alert from "@components/auth/ErrAlert";

export default function SigninPasswordPage() {
    const {
        contact,
        handleSetPassword,
        submitPassword,
        errors,
        password,
        isSubmitting,
        authT,
        t
    } = useLoginPassword();
    return (
        <Stack sx={{
            p: 0, width: "100%", m: { xs: 0, sm: "auto", md: "auto" },
            opacity: isSubmitting ? 0.5 : 1,
            pointerEvents: isSubmitting ? 'none' : 'auto',
            transition: 'opacity 0.4s ease-in-out',
            mt: 0
        }}>
            <Card variant="outlined" sx={{ m: 0, p: 0, pt: 0, width: "100%" }}>
                <Box
                    component="form"
                    color='text.secondary'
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
                                borderTopRightRadius: 0,
                                borderBottomRightRadius: 0,
                                paddingLeft: 1,
                                paddingRight: 1
                            }} />
                            <Chip component={NextLink} href="/log-in" label={authT("edit")} size="medium" sx={(theme) => ({
                                borderRadius: 10,
                                borderTopLeftRadius: 0,
                                borderBottomLeftRadius: 0,
                                bgcolor: "transparent",
                                cursor: "pointer",
                                "&:hover": {
                                    bgcolor: "rgba(0, 0, 0, 0.1)"
                                },
                            })} />
                        </Box>
                    </div>

                    {(errors?.general) && (
                        <Alert severity="error"> {errors?.general} </Alert>
                    )}

                    <Typography variant='caption'> {t("passwordStep.enterYourPassword")} </Typography>

                    <PasswordField
                        required
                        value={password}
                        error={!!errors.password}
                        helperText={errors.password}
                        onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleSetPassword(e.target.value)}
                        fullWidth
                        id="password"
                        placeholder="•••••••••"
                        name="password"
                        label={t("passwordStep.password")}
                        autoComplete="password"
                        variant="outlined"
                        withIcon={true}
                    />
                    <Box component={Link} href='/reset-password' sx={{ textAlign: "left" }}> {t("passwordStep.forgotPassword")} </Box>

                    <Button
                        type="submit"
                        variant="contained"
                        fullWidth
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
                            submitPassword();
                        }}
                    >
                        {authT("continueButton")}
                    </Button>

                    <Typography sx={{ textAlign: 'center', mt: 2, mb: 2 }}>
                        {t("dontHaveAccount")} {' '}
                        <Link
                            href="/sign-up"
                            variant="body2"
                            sx={{ alignSelf: 'center' }}
                        >
                            {t("signupTxt")}
                        </Link>
                    </Typography>
                </Box>
            </Card>
        </Stack >
    );
}
