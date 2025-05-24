'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import TextField from "./TextField";
import Typography from '@mui/material/Typography';
import Stack from '@mui/material/Stack';
import MuiCard from '@mui/material/Card';
import PasswordField from './PasswordField';
import InputAdornment from '@mui/material/InputAdornment';
import { styled } from '@mui/material/styles';
import Link from '@mui/material/Link';
import AccountCircle from "@mui/icons-material/AccountCircle";
import Chip from '@mui/material/Chip';


const Card = styled(MuiCard)(({ theme }) => ({
    borderRadius: '3em',
    display: 'flex',
    flexDirection: 'column',
    alignSelf: 'center',
    width: '100%',
    p: { xs: theme.spacing(3), sm: theme.spacing(3), md: theme.spacing(4) },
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
        padding: theme.spacing(7),
    },
}));

export default function AuthForm({ isLogin }: { isLogin?: boolean }) {

    return (
        <Container sx={{ height: 'fit-content', m: '0 auto', }}>
            <Box
                component="img"
                src="/assets/images/name.png"
                sx={() => ({
                    width: { xs: '110px', sm: "120px" },
                    height: { xs: '30px', sm: '30px' },
                    m: 'auto',
                    mb: 1
                })}
            />
            <Card variant="outlined" sx={{ display: 'flex', gap: 5 }} >
                <Typography
                    component="h1"
                    variant="h3"
                    sx={{ width: '100%', display: isLogin ? 'none' : 'block' }}
                >
                    {isLogin ? 'Enter your password' : 'Create your account'}
                </Typography>

                <Box
                    component="form"
                    color='text.secondary'
                    sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 1 }, }}
                >

                    <div style={{ display: isLogin ? 'block' : 'none' }}>
                        <AccountCircle
                            sx={{
                                color: 'white',
                                width: "100%",
                                height: {
                                    sm: "120px",
                                    xs: "150px",
                                },
                                margin: "0 auto",
                            }}
                        />

                        <Chip label="Umarbellokanwa@gmail.com" size="medium" disabled sx={{ textAlign: "center", width: 'fit-content', m: 'auto', mb: 1, p: 1, borderRadius: 11 }} />
                    </div>

                    <div style={{ display: isLogin ? 'none' : 'block' }}>
                        <div style={{ textAlign: "center", paddingBottom: 10 }}> Set your password to continue </div>
                        <TextField
                            required
                            disabled
                            id="email"
                            placeholder="your@gmail.com"
                            name="email"
                            label="Email address"
                            autoComplete="email"
                            value="Umarbellokanwa@gmail.com"
                            variant="outlined"
                            slotProps={{
                                inputLabel: {
                                    shrink: true,
                                },
                                input: {
                                    endAdornment: (
                                        <InputAdornment position="end">
                                            <span style={{ color: 'white' }}> Edit </span>
                                        </InputAdornment>
                                    ),
                                },
                            }}
                        />
                    </div>

                    <PasswordField
                        required
                        id="password"
                        placeholder="•••••••••"
                        name="password"
                        label="Password"
                        autoComplete="password"
                        variant="outlined"
                        withIcon={true}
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

                    <Typography sx={{ textAlign: 'center', mt: 2 }}>
                        Already have an account? {' '}
                        <Link
                            href="/material-ui/getting-started/templates/sign-in/"
                            variant="body2"
                            sx={{ alignSelf: 'center' }}
                        >
                            Sign in
                        </Link>
                    </Typography>
                </Box>
            </Card>
        </Container>
    );
}
