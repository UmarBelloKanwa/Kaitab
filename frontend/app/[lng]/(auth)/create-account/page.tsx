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

export default function SignupPage() {
    const { inputsData, errors, handleSetInputsData, submitContact, isSubmitting } = useSignupPage();
    return (
        <>
            <Grid size='grow' color="text.secondary" sx={{
                width: '97%',
                m: 'auto',
                height: 'fit-content',
                p: 'auto',
            }}>
                <Box
                    component="img"
                    src="/assets/images/name.png"
                    sx={() => ({
                        width: { xs: '110px', sm: "150px" },
                        height: { xs: '30px', sm: '40px' },
                        m: 'auto',
                        mt: 0,
                        mb: 0,
                    })}
                />
                <Typography
                    variant="h4"
                    fontWeight="bold"
                    sx={{
                        fontSize: { xs: '15px', sm: '15px', md: '17px' },
                        ml: { xs: 1.8 },
                        mr: { xs: 1.8 },
                        mb: 5
                    }}
                > Knowledge Andvancement & Integrition Through Accessible Bridging </Typography>
                <Box sx={{ display: { xs: 'none', sm: 'none', md: 'block' } }}>
                    <ContinueWithOthersPlatforms />
                </Box>
            </Grid>
            <Divider
                orientation="vertical"
                variant="middle"
                flexItem
                sx={{ display: { xs: 'none', sm: 'none', md: 'block' }, m: '2em auto', }}
            />
            <Grid
                size='grow'
                sx={{
                    p: { sm: 0 },
                    m: 0, width: '100%',
                }}
            >
                <Stack sx={{
                    opacity: isSubmitting ? 0.5 : 1,
                    pointerEvents: isSubmitting ? 'none' : 'auto',
                    transition: 'opacity 0.4s ease-in-out'
                }
                }>
                    <Card variant="outlined">
                        <Typography
                            component="h1"
                            variant="h3"
                            sx={{ width: '100%' }}
                        >
                            Create an account
                        </Typography>
                        <Box
                            component="form"
                            color="text.secondary"
                            action={submitContact}
                            sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 1 }, }}
                        >

                            <TextField
                                required
                                placeholder="Email address or phone number"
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
                                Continue
                            </Button>
                            <Box sx={{ display: { xs: 'block', sm: 'block', md: 'none' }, mt: 0 }}>
                                <Divider>
                                    <Typography sx={{ color: 'text.secondary' }}>or</Typography>
                                </Divider>
                                <ContinueWithOthersPlatforms />
                            </Box>
                        </Box>

                        <Divider>
                            <Typography sx={{ color: 'text.secondary' }}>or</Typography>
                        </Divider>
                        <Typography sx={{ textAlign: 'center' }}>
                            Already have an account? &nbsp; {' '}
                            <Link
                                href="/log-in"
                            >
                                Sign in
                            </Link>
                        </Typography>
                    </Card>
                </Stack >
            </Grid>
        </>
    )
}