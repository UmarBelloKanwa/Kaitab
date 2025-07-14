"use client";

import * as React from 'react';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Grid from '@mui/material/Grid';
import AskInputBase from '@components/ask/QuestionInput';
import Divider from '@mui/material/Divider';

export default function ResultPage() {
    return (
        <Box component="main" sx={{ height: "100vh", boxSizing: "border-box", m: 0, }}>
            <Grid container rowSpacing={1} columnSpacing={{ xs: 1, sm: 2, md: 3 }} sx={{ gap: 0 }}>
                <Grid size={4.1} sx={{ height: "100vh" }}>
                    <Box sx={{ height: "100vh", color: "text.secondary", position: "relative", top: 0 }}>
                        <Box
                            component="img"
                            alt="Calculus"
                            src="/assets/images/calculus.webp"
                            sx={() => ({
                                width: '100%',
                                height: '220px',
                                m: 'auto',
                                mt: 0,
                                mb: 0,
                            })}
                        />
                        <Box sx={{ p: 4, pt: 0.7, pb: 1.5 }}>
                            <Typography component={"h1"} variant='h6' color='primary'> Calculus </Typography>
                            <Typography variant='caption' > Mathematics </Typography>
                        </Box>
                        <Divider orientation="horizontal" variant="fullWidth" sx={{}} />
                        <Box sx={{ pl: 4, pr: 4, pt: 1, pb: 2, display: "flex", flexDirection: "column", gap: 1 }}>
                            <Typography component={"h6"} color='primary' sx={{ fontWeight: "900" }}> Meaning </Typography>
                            <Typography variant='body2' color='text.secondary'> Calculus is a branch of mathematics that studies change and motion using derivatives and integrals. It helps analyze rates of change (differentiation) and accumulation of quantities (integration). </Typography>
                        </Box>
                        <Box sx={{
                            position: "absolute",
                            left: "50%",
                            m: "auto",
                            transform: "translate(-50%, 0%)",
                            bottom: 15,
                            width: "95%",
                            display: "flex",
                            flexDirection: "column",
                            alignItems: "center",
                            justifyContent: "center",
                            textAlign: "center"
                        }}>
                            <AskInputBase borderRadius={4} />
                        </Box>
                    </Box>
                </Grid>
                <Grid size="grow">
                    <Box sx={{ bgcolor: "rgba(0, 0, 0, 0.3)", p: 1, height: "99vh" }}>
                    </Box>
                </Grid>
            </Grid>
        </Box>
    );
}
