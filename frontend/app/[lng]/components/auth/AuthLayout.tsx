'use client';
import * as React from "react";
import Container from '@mui/material/Container';
import Box from "@mui/material/Box";

export default function AuthLayout({ children }: { children: React.ReactNode; }) {
    return (
        <Container
            sx={(theme) => ({
                display: 'flex',
                alignItems: 'center',
                flexDirection: 'column',
                justifyContent: 'center',
                textAlign: "center",
                minHeight: '100vh',
                m: 'auto',
                p: { xs: 2, sm: 0, md: 0 },
            })}
        >
            <Box
                sx={(theme) => ({
                    backgroundImage: 'radial-gradient(ellipse at 50% 50%, hsl(210, 100%, 97%), hsl(0, 0%, 100%))',
                    backgroundRepeat: 'no-repeat',
                    ...theme.applyStyles('dark', {
                        backgroundImage: 'radial-gradient(at 50% 50%, hsla(273, 88.30%, 36.90%, 0.22), rgba(9, 11, 17, .3))',
                        backgroundRepeat: 'no-repeat',
                    }),
                    borderRadius: { xs: 5, sm: 7, md: 17 },
                    boxShadow: theme.shadows[1],
                    p: { sm: 3 },
                    pt: { xs: 5 },
                    mt: { xs: 7 }
                })}
            >
                {children}
            </Box>
        </Container>
    )
}