'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Typography from '@mui/material/Typography';
import OtpInput from '@components/auth/OtpInput';
import { Card, Stack } from '@components/auth/StyledContainers';
import useVerifyOtp from '@hooks/auth/useVerifyOtp';
import PageLayout from "../create-account/layout";
import StepLayout from "../create-account/(step)/layout";

export default function OtpPage() {
    const { user } = useVerifyOtp();

    return (
        <PageLayout>
            <StepLayout>
                <Stack sx={{ height: 'fit-content', m: 'auto', }}>
                    <Card variant="outlined" sx={{ display: 'flex', alignItems: 'center', flexDirection: 'column' }} >
                        <Typography
                            component="h1"
                            variant="h2"
                            sx={{ width: '100%' }}
                        >
                            Check your inbox
                        </Typography>

                        <Box
                            component="form"
                            color="text.secondary"
                            sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 1 }, }}
                        >
                            <div style={{ textAlign: "center", paddingBottom: 10 }}> Enter the verfication codes we just sent <br /> {user.contact} </div>

                            <OtpInput onChange={() => { }} />
                            <div style={{ textAlign: "left", marginLeft: 3 }}> Resend Code </div>
                            <Button
                                type="submit"
                                variant="contained"
                                sx={{
                                    width: "50%",
                                    margin: "auto",
                                    borderRadius: 2,
                                    mt: 3
                                }}

                            >
                                Continue
                            </Button>
                        </Box>
                    </Card>
                </Stack >
            </StepLayout>
        </PageLayout>
    );
}