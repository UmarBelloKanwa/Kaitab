'use client';

import * as React from 'react';
import Box from '@mui/material/Box';
import Grid from '@mui/material/Grid';

export default function SignupStepsLayout({ children }: { children: React.ReactNode; }) {
    return (
        <>
            <Grid
                size='grow'
                sx={{
                    p: { sm: 0 },
                    m: 0, width: 'auto',
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    gap: 0
                }}
            >
                <Box
                    component="img"
                    src="/assets/images/name.png"
                    sx={() => ({
                        width: { xs: '110px', sm: "130px" },
                        height: { xs: '30px', sm: '30px' },
                        m: 'auto',
                        mt: { xs: 0, sm: 0, md: 1.5, }
                    })}
                />
                <Box sx={{ width: { xs: '90vw', sm: '75vw', md: '39vw' }, m: 'auto' }}>
                    {children}
                </Box>

            </Grid>
        </>
    )
}