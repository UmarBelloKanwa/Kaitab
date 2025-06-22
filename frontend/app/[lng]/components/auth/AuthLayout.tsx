'use client';
import * as React from "react";
import Container from '@mui/material/Container';
import Box from "@mui/material/Box";
import SelectLang from "@components/SelectLang";


export default function AuthLayout({ children }: { children: React.ReactNode; }) {
    return (
        <Container
            sx={{
                display: 'flex',
                flexDirection: 'column',
                textAlign: "center",
                minHeight: '100vh',
                m: 'auto',
                p: { xs: 2, sm: 0, md: 0 },
            }}
        >
            <SelectLang />
            <Box
                /*sx={(theme) => ({
                    backgroundImage: 'radial-gradient(ellipse at 50% 50%, hsl(210, 100%, 97%), hsl(0, 0%, 100%))',
                    backgroundRepeat: 'no-repeat',
                    ...theme.applyStyles('dark', {
                        backgroundImage: 'radial-gradient(at 50% 50%, hsla(273, 88.30%, 36.90%, 0.22), rgba(9, 11, 17, .3))',
                        backgroundRepeat: 'no-repeat',
                    }),
                    borderRadius: { xs: 5, sm: 7, md: 17 },
                    boxShadow: theme.shadows[1]
                })}*/
                sx={(theme) => ({
                    flex: 1,
                    display: 'flex',
                    alignItems: 'center',
                    flexDirection: 'column',
                    justifyContent: 'center',
                    p: 0,

                    backgroundImage: 'radial-gradient(ellipse at 50% 50%, hsl(210, 100%, 97%), hsl(0, 0%, 100%))',
                    backgroundRepeat: 'no-repeat',
                    ...theme.applyStyles('dark', {
                        backgroundImage: 'radial-gradient(at 50% 50%, hsla(273, 88.30%, 36.90%, 0.22), rgba(9, 11, 17, .3))',
                        backgroundRepeat: 'no-repeat',
                    }),
                    borderRadius: { xs: 5, sm: 7, md: 17 },
                    boxShadow: theme.shadows[1]
                })}
            >
                {children}
            </Box>
        </Container>
    )
}