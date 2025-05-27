'use client';

import * as React from 'react';
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import Divider from '@mui/material/Divider';
import Grid from '@mui/material/Grid';
import ContinueWithOthersPlatforms from '../../components/auth/ContinueWithOthersPlatforms';
import SignupForm from '../../components/auth/SignupForm';
import OtpCard from '../../components/auth/OtpCard';
import { useSignupContext } from '../../context/auth/SignupContext';
export default function Signup() {
    const { steps, step } = useSignupContext();

    return (
        <Box sx={{
            flexGrow: 1,
            height: '100%',
        }}>
            <Grid
                container
                spacing={1}
                direction={{ xs: 'column', sm: 'column', md: 'row' }}
                sx={{
                    justifyContent: "center",
                    alignItems: "center",
                    width: '100%',
                    m: 'auto 0',
                    p: 0,
                }}>
                {!(step.current !== steps.CONTACT) && (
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
                )}
                {!(step.current != steps.CONTACT) && (
                    <Divider
                        orientation="vertical"
                        variant="middle"
                        flexItem
                        sx={{ display: { xs: 'none', sm: 'none', md: 'block' }, m: '2em auto', }}
                    />
                )
                }
                <Grid
                    size='grow'
                    sx={{
                        p: { sm: 0 },
                        m: 0, width: '100%',
                        ...(!(step.current == steps.CONTACT) && {
                            width: { xs: '90vw', sm: '75vw', md: '39vw' }
                        })
                    }}
                >
                    {(step.current === steps.CONTACT || step.current === steps.PASSWORD) && <SignupForm />}
                    {step.current === steps.OTP && <OtpCard />}
                </Grid>
            </Grid>
        </Box>
    )
}
