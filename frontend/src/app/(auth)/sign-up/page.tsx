'use client';

import * as React from 'react';
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import Divider from '@mui/material/Divider';
import Grid from '@mui/material/Grid';
import ContinueWithOthersPlatforms from '@components/auth/ContinueWithOthersPlatforms';
import useSignupPage from "@hooks/auth/useSignupPage";
import Button from '@mui/material/Button';
import TextField from "@components/auth/TextField";
import Link from 'next/link';
import AccountCircle from '@mui/icons-material/AccountCircle';
import InputAdornment from '@mui/material/InputAdornment';
import { Card, Stack } from '@components/auth/StyledContainers';
import Alert from "@components/auth/ErrAlert";
import Intro from '@components/auth/Intro';

export default function SignupPage() {
    const { inputsData, errors, handleSetInputsData, submitContact, isSubmitting, authT,
        signupT } = useSignupPage();
    return (
        <>
            <Intro />
            <Grid
                size='grow'
                sx={{
                    p: { sm: 0, xs: 1.5, md: 0 },
                    m: 0,
                    width: '100%',
                }}
            >
                <Stack sx={{
                    opacity: isSubmitting ? 0.5 : 1,
                    pointerEvents: isSubmitting ? 'none' : 'auto',
                    transition: 'opacity 0.4s ease-in-out',
                    p: 0
                }}>
                    <Card variant="outlined" sx={{ width: { xs: '100%', sm: '70%', md: '85%' } }} >
                        <Typography
                            component="h1"
                            variant="h4"
                            sx={{ width: '100%' }}
                        >
                            {signupT('title')}
                        </Typography>
                        {(errors?.general) && (
                            <Alert severity="error" sx={{ textAlign: 'left' }}> {errors?.general} </Alert>
                        )}
                        <Box
                            component="form"
                            color="text.secondary"
                            action={submitContact}
                            sx={{ display: 'flex', flexDirection: 'column', width: '100%', gap: 2, p: { xs: 0, sm: 1.5, md: 1 }, }}
                        >

                            <TextField
                                required
                                placeholder={authT('contactPlaceholder')}
                                name="contact"
                                autoComplete="contact"
                                variant="outlined"
                                value={inputsData.contact}
                                error={!!errors.contact}
                                helperText={errors.contact}
                                onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleSetInputsData('contact', e.target.value)}
                                sx={{ mb: 0.5, mt: { xs: 2, sm: 0 } }}
                                slotProps={{
                                    inputLabel: {
                                        shrink: true,
                                    },
                                    input: {
                                        startAdornment: (
                                            <InputAdornment position="start">
                                                <AccountCircle />
                                            </InputAdornment>
                                        ),
                                    },
                                }}
                            />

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
                            >
                                {authT('continueButton')}
                            </Button>
                            <Box sx={{ display: { xs: 'block', sm: 'block', md: 'none' }, mt: 0 }}>
                                <Divider>
                                    <Typography sx={{ color: 'text.secondary' }}>{authT('or')}</Typography>
                                </Divider>
                                <ContinueWithOthersPlatforms />
                            </Box>
                        </Box>

                        <Divider>
                            <Typography sx={{ color: 'text.secondary' }}>or</Typography>
                        </Divider>
                        <Typography sx={{ textAlign: 'center' }}>
                            {authT('alreadyHaveAccount')}&nbsp;{' '}
                            <Link
                                href="/log-in"
                            >
                                {signupT("signinText")}
                            </Link>
                        </Typography>
                    </Card>
                </Stack >
            </Grid >
        </>
    )
}