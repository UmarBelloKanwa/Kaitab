'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import TextField from "../../components/auth/TextField";
import Typography from '@mui/material/Typography';
import { Card, Stack } from '../../components/auth/StyledContainers';

export default function ForgotPassword(props: { disableCustomTheme?: boolean }) {
    return (
        <Stack sx={{ height: 'fit-content', m: 'auto', }}>
            <Card variant="outlined" sx={{ display: 'flex', gap: 7 }}>
                <Typography
                    component="h1"
                    variant="h3"

                    sx={{ width: '100%' }}
                >
                    Forgotten Password
                </Typography>

                <Box
                    component="form"
                    sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: 0, }}
                >
                    <TextField
                        required
                        id="email"
                        placeholder="Your@gmail.com"
                        name="email"
                        label="Email"
                        autoComplete="email"
                        variant="outlined"
                    />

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
