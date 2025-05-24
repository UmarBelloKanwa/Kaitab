'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import TextField from "./TextField";
import Typography from '@mui/material/Typography';
import Stack from '@mui/material/Stack';
import MuiCard from '@mui/material/Card';
import { styled } from '@mui/material/styles';

const Card = styled(MuiCard)(({ theme }) => ({
    borderRadius: '3em',
    display: 'flex',
    flexDirection: 'column',
    alignSelf: 'center',
    width: '100%',
    padding: theme.spacing(4),
    gap: theme.spacing(2),
    margin: 'auto',
    boxShadow:
        'hsla(220, 30%, 5%, 0.05) 0px 5px 15px 0px, hsla(220, 25%, 10%, 0.05) 0px 15px 35px -5px',
    ...theme.applyStyles('dark', {
        boxShadow:
            'hsla(220, 30%, 5%, 0.5) 0px 5px 15px 0px, hsla(220, 25%, 10%, 0.08) 0px 15px 35px -5px',
    }),
}));

const Container = styled(Stack)(({ theme }) => ({
    height: '100%', //'calc((1 - var(--template-frame-height, 0)) * 100dvh)',
    p: { xs: 0, sm: theme.spacing(2) },
    [theme.breakpoints.up('sm')]: {
        padding: theme.spacing(4),
    },
}));

export default function ForgotPassword(props: { disableCustomTheme?: boolean }) {

    return (
        <Container sx={{ height: 'fit-content', m: 'auto', }}>
            <Card variant="outlined" sx={{display: 'flex', gap: 7}}>
                 <Typography
                    component="h1"
                    variant="h3"
                  
                    sx={{ width: '100%'}}
                >
                    Forgotten Password
                </Typography>
               
                <Box
                    component="form"
                    sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: 0,  }}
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
        </Container>
    );
}
