'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Typography from '@mui/material/Typography';
import PasswordField from '@components/auth/PasswordField';
import Link from '@mui/material/Link';
import AccountCircle from "@mui/icons-material/AccountCircle";
import Chip from '@mui/material/Chip';
import { Card, Stack } from '@components/auth/StyledContainers';
import NextLink from 'next/link';
export default function SigninPasswordForm() {

    return (
        <Stack sx={{ p: 0, width: "100%", m: { xs: 0, sm: "auto", md: "auto" } }}>
            <Card variant="outlined" sx={{ m: 0, p: 0, pt: 0, width: "100%" }}>
                <Box
                    component="form"
                    color='text.secondary'
                    sx={{ display: "flex", width: { xs: "97%", sm: "85%", md: "85%" }, flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 1 }, pt: 0 }}
                >
                    <div
                        style={{
                            display: "flex",
                            flexDirection: "column",
                            alignItems: "center",
                            justifyContent: "center",
                            marginBottom: "0.5em"
                        }}
                    >
                        <AccountCircle
                            sx={(theme) => ({
                                width: "100%",
                                height: {
                                    sm: "120px",
                                    xs: "150px",
                                },
                                mb: 1,
                                color: theme.palette.primary.main
                            })}
                        />

                        <Box
                            sx={{
                                display: 'flex',
                                alignItems: 'center',
                                border: '1px solid',
                                borderColor: 'divider',
                                borderRadius: 3,
                                color: 'text.secondary',
                            }}
                        >
                            <Chip label="Umarbellokanwa@gmail.com" size="medium" sx={{
                                borderRadius: 10,
                                borderTopRightRadius: 0,
                                paddingLeft: 1,
                                paddingRight: 1
                            }} />
                            <Chip component={NextLink} href="/log-in" label="Edit" size="medium" sx={(theme) => ({
                                borderRadius: 10,
                                bgcolor: "transparent",
                                cursor: "pointer",
                                color: theme.palette.primary.light,
                                "&:hover": {
                                    bgcolor: "rgba(0, 0, 0, 0.1)"
                                },
                            })} />
                        </Box>

                    </div>
                    <Typography variant='caption'> Enter your password to log in </Typography>


                    <PasswordField
                        required
                        fullWidth
                        id="password"
                        placeholder="•••••••••"
                        name="password"
                        label="Password"
                        autoComplete="password"
                        variant="outlined"
                        withIcon={true}
                    />
                    <div style={{ textAlign: "left" }}> Forgot password </div>

                    <Button
                        type="submit"
                        variant="contained"
                        fullWidth
                        loadingPosition="end"
                        color='secondary'
                        sx={{
                            width: "65%",
                            margin: "auto",
                            borderRadius: 2,
                            mt: 1
                        }}
                    >
                        Continue
                    </Button>

                    <Typography sx={{ textAlign: 'center', mt: 2, mb: 2 }}>
                        Don't have an account? {' '}
                        <Link
                            href="/signin/"
                            variant="body2"
                            sx={{ alignSelf: 'center' }}
                        >
                            Sign up
                        </Link>
                    </Typography>
                </Box>
            </Card>
        </Stack >
    );
}
