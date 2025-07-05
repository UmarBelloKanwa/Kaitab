'use client';

import * as React from 'react';
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import Alert from "@components/auth/ErrAlert";
import Divider from '@mui/material/Divider';
import Button from '@mui/material/Button';
import TextField from "@components/auth/TextField";
import InputAdornment from '@mui/material/InputAdornment';
import { Card, Stack } from '@components/auth/StyledContainers';
import PasswordField from "@components/auth/PasswordField";
import usePasswordPage from '@hooks/auth/usePasswordPage';
import Link from 'next/link';
import { useTheme } from '@mui/material/styles';
import AccountCircle from '@mui/icons-material/AccountCircle';


export default function SignupPasswordPage() {
    const {
        inputsData,
        errors,
        handleSetInputsData,
        submitData,
        isSubmitting,
        passwordRules,
        authT,
        signupT
    } = usePasswordPage();
    const theme = useTheme();
    return (
        <Stack sx={{
            opacity: isSubmitting ? 0.5 : 1,
            pointerEvents: isSubmitting ? 'none' : 'auto',
            transition: 'opacity 0.4s ease-in-out',
            mt: 0
        }}>
            <Card variant="outlined" sx={{ alignItems: 'unset', }}>
                <Typography
                    component="h1"
                    variant="h4"
                    sx={{ width: '100%' }}
                >
                    {signupT("passwordStep.title")}
                </Typography>
                <Box
                    component="form"
                    color="text.secondary"
                    sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 1 }, }}
                >
                    {(errors?.general) && (
                        <Alert severity="error"> {errors?.general} </Alert>
                    )}
                    <div style={{ textAlign: "center", paddingBottom: 10 }}> {signupT("passwordStep.setYourPassword")} </div>
                    <TextField
                        required
                        value={inputsData.contact}
                        placeholder={authT("contactPlaceholder")}
                        name="contact"
                        label={inputsData.contact_type === 'email' ? signupT("passwordStep.emailLabel") : signupT("passwordStep.phoneNumberLabel")}
                        error={!!errors.contact}
                        helperText={errors.contact}
                        disabledClearIcon
                        disabled
                        variant="outlined"
                        sx={{ color: theme.palette.primary.main }}
                        slotProps={{
                            input: {
                                startAdornment: (
                                    <InputAdornment position="start">
                                        <AccountCircle />
                                    </InputAdornment>
                                ),
                                endAdornment: (
                                    <InputAdornment position="end" sx={{ cursor: 'pointer', fontSize: '0.8rem' }}>
                                        <Link color="text.primary" href={'/sign-up'} style={{ textDecoration: 'none', color: theme.palette.primary.light }}> {authT("edit")} </Link>
                                    </InputAdornment>
                                ),
                            },
                        }}
                    />

                    <PasswordField
                        required
                        value={inputsData.password}
                        error={!!errors.password}
                        helperText={errors.password}
                        onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleSetInputsData('password', e.target.value)}
                        placeholder="•••••••••"
                        name="password"
                        label={authT("passwordLabel")}
                        autoComplete="password"
                        variant="outlined"
                        withIcon={true}
                    />
                    {passwordRules.length > 0 && inputsData.password && (
                        <Box
                            component="ul"
                            sx={(theme) => ({
                                display: 'block',
                                py: 1,
                                border: `1px solid ${theme.palette.divider}`,
                                borderRadius: 1,
                                textAlign: 'left',
                                mb: 1,
                                pl: 3, // indentation
                                m: 0, // remove default margin
                                listStyleType: 'disc',

                                mt: 1
                            })}
                        >
                            <Typography
                                variant="caption"
                                color="text.secondary"
                                sx={{ fontWeight: 500, ml: -1 }}
                            >
                                {authT("errorMessages.passwordMustContain")}
                            </Typography>

                            {
                                passwordRules.map((rule, i) => (
                                    <Box
                                        component="li"
                                        key={i}
                                        sx={{
                                            typography: 'body2',
                                            mb: 0.5,
                                            ml: 1.5,
                                            mt: i === 0 ? 0.7 : 0,
                                        }}
                                    >
                                        {rule.label}
                                    </Box>
                                ))}
                        </Box>
                    )}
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
                        }}
                        onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                            e.preventDefault();
                            submitData();
                        }}
                    >
                        {authT("continueButton")}
                    </Button>
                </Box>
                <Divider>
                    <Typography sx={{ color: 'text.secondary' }}>or</Typography>
                </Divider>
                <Typography sx={{ textAlign: 'center' }}>
                    {authT("alreadyHaveAccount")} &nbsp; {' '}
                    <Link
                        href="/log-in"
                    >
                        {signupT("signinText")}
                    </Link>
                </Typography>
            </Card>
        </Stack >

    )
};