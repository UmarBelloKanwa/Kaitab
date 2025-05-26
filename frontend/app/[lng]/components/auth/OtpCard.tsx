'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Typography from '@mui/material/Typography';
import OtpInput from './OtpInput';
import { Card, Stack } from './StyledContainers';

export default function OtpCard(props: { disableCustomTheme?: boolean }) {

    return (
        <Stack sx={{ height: 'fit-content', m: 'auto', }}>
            <Card variant="outlined" sx={{ display: 'flex', gap: 5 }}>
                <Typography
                    component="h1"
                    variant="h3"
                    sx={{ width: '100%' }}
                >
                    Confirm Your Email
                </Typography>

                <Box
                    component="form"
                    sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 3, p: { sm: 1.5, md: 1 }, }}
                >
                    <div style={{ textAlign: "left", marginLeft: 3 }}> One time password code have sent to your email </div>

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
        </Stack>
    );
}
