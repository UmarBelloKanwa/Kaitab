'use client';

import * as React from 'react';
import Box from "@mui/material/Box";
import Grid from '@mui/material/Grid';

export default function SignupLayout({ children }: { children: React.ReactNode; }) {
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
                {children}
            </Grid>
        </Box>
    )
}