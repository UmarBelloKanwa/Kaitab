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
                    width: 'auto',
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    gap: { xs: 3, md: 0, sm: 3 }
                }}
            >
                <Box
                    component="img"
                    src="/assets/images/name.png"
                    sx={() => ({
                        width: { xs: '110px', sm: "140px" },
                        height: { xs: '30px', sm: '37px', md: '33px' },
                        m: 'auto',
                        mt: { xs: 0, sm: 0, md: 3, },
                        mb: 0
                    })}
                />
                <Box sx={{ width: { xs: '90vw', sm: '75vw', md: '39vw' }, m: 'auto', mt: -2 }}>
                    {children}
                </Box>
            </Grid>
        </>
    )
}