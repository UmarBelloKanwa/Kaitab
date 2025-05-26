'use client';

import * as React from 'react';
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import Divider from '@mui/material/Divider';
import EmailCard from "../../components/auth/EmailCard";
import Grid from '@mui/material/Grid';
import ContinueWithOthersPlatforms from '../../components/auth/ContinueWithOthersPlatforms';
import AuthForm from '../../components/auth/SigninForm';
import AuthLayout from '../layout';
import OtpCard from '../../components/auth/OtpCard';

export default function SigninPage() {
    const [isOtp, setIsOtp] = React.useState(false);
    return (
        <AuthLayout>

            <Box sx={{
                flexGrow: 1,
                height: '100%',
            }}>
                <Grid sx={{ display: isOtp ? 'block' : 'none', width: { xs: '90vw', sm: '75vw', md: '39vw', } }}>
                    <AuthForm isLogin={true} />
                </Grid>
                <Grid container spacing={1} direction={{ xs: 'column', sm: 'column', md: 'row' }} sx={{
                    display: isOtp ? 'none' : 'flex',
                    justifyContent: "center",
                    alignItems: "center",
                    width: '100%',
                    m: 'auto 0',
                    p: 0,
                }}>
                    <Grid size='grow' color="text.secondary" sx={{
                        width: '97%',
                        m: 'auto',
                        height: 'fit-content',
                        p: 'auto'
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
                        <Typography variant="h4" fontWeight="bold" sx={{ fontSize: { xs: '15px', sm: '15px', md: '17px' }, ml: { xs: 1.8 }, mr: { xs: 1.8 }, mb: 5 }}> Knowledge Andvancement & Integrition Through Accessible Bridging </Typography>
                        <Box sx={{ display: { xs: 'none', sm: 'none', md: 'block' } }}>
                            <ContinueWithOthersPlatforms />
                        </Box>
                    </Grid>
                    <Divider orientation="vertical" variant="middle" flexItem sx={{ display: { xs: 'none', sm: 'none', md: 'block' }, m: '2em auto', }} />
                    <Grid size='grow' sx={{ p: { sm: 0 }, m: 0, width: '100%' }}>
                        <EmailCard isLogin={true} />
                    </Grid>
                </Grid>
            </Box>
        </AuthLayout>
    )
}
