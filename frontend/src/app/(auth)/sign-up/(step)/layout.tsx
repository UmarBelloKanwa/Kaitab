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
                    m: 0,
                    width: '100%',
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    justifyContent: 'center',
                    height: "fit-content",
                    gap: { xs: 5, md: 0, sm: 3 }
                }}
            >
                <Box
                    component="img"
                    src="/assets/images/name.png"
                    sx={() => ({
                        width: { xs: '100px', sm: "110px", md: "100px" },
                        height: { xs: '25px', sm: '30px', md: '25px' },
                        m: 'auto',
                        mt: { xs: 0, sm: 0, md: 0, },
                        mb: 0
                    })}
                />
                <Box sx={{
                    width: { xs: '95vw', sm: '75vw', md: '37vw' },
                    m: 'auto',
                    p: 0,
                }}>
                    {children}
                </Box>
            </Grid>
        </>
    )
}