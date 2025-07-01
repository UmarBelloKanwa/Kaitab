'use client';

import * as React from 'react';
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import Alert from "@components/auth/ErrAlert";
import Divider from '@mui/material/Divider';
import Button from '@mui/material/Button';
import { Card, Stack } from '@components/auth/StyledContainers';
import PasswordField from "@components/auth/PasswordField";
import usePasswordPage from '@hooks/auth/usePasswordPage';
import Link from 'next/link';
import { useTheme } from '@mui/material/styles';

export default function ResetNewPasswordPage() {
    const {
        inputsData,
        errors,
        handleSetInputsData,
        submitData,
        isSubmitting,
        passwordRules,
    } = usePasswordPage();
    const theme = useTheme();
    return (
        <Stack sx={{
            opacity: isSubmitting ? 0.5 : 1,
            pointerEvents: isSubmitting ? 'none' : 'auto',
            transition: 'opacity 0.4s ease-in-out',
            mt: 0
        }}>
            <Card variant="outlined" sx={{ alignItems: 'unset', }}>
                <Typography
                    component="h1"
                    variant="h3"
                    sx={{ width: '100%' }}
                >
                    Reset your password
                </Typography>
                <Typography color="text.secondary"> Enter a new password below to change <br /> your pasword </Typography>

                <Box
                    component="form"
                    color="text.secondary"
                    sx={{ display: 'flex', flexDirection: 'column', gap: 3, p: { sm: 1.5, md: 1 }, }}
                >
                    {(errors?.general) && (
                        <Alert severity="error"> {errors?.general} </Alert>
                    )}

                    <PasswordField
                        required
                        value={inputsData.password}
                        error={!!errors.password}
                        helperText={errors.password}
                        onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleSetInputsData('password', e.target.value)}
                        placeholder="•••••••••"
                        name="password"
                        label="New password"
                        autoComplete="password"
                        variant="outlined"
                        withIcon={true}
                    />

                    <PasswordField
                        required
                        disabled
                        error={!!errors.password}
                        helperText={errors.password}
                        name="password"
                        label="Re-enter new password"
                        autoComplete="password"
                        variant="outlined"
                        withIcon={true}
                        sx={{
                            opacity: 0.5,
                            pointerEvents: 'none',
                            transition: 'opacity 0.4s ease-in-out',
                        }}
                    />
                    {passwordRules.length > 0 && inputsData.password && (
                        <Box
                            component="ul"
                            sx={(theme) => ({
                                display: 'block',
                                py: 1,
                                border: `1px solid ${theme.palette.divider}`,
                                borderRadius: 1,
                                textAlign: 'left',
                                mb: 1,
                                pl: 3, // indentation
                                m: 0, // remove default margin
                                listStyleType: 'disc',

                                mt: 1
                            })}
                        >
                            <Typography
                                variant="caption"
                                color="text.secondary"
                                sx={{ fontWeight: 500, ml: -1 }}
                            >
                                Your password must contain:
                            </Typography>

                            {
                                passwordRules.map((rule, i) => (
                                    <Box
                                        component="li"
                                        key={i}
                                        sx={{
                                            typography: 'body2',
                                            mb: 0.5,
                                            ml: 1.5,
                                            mt: i === 0 ? 0.7 : 0,
                                        }}
                                    >
                                        {rule.label}
                                    </Box>
                                ))}
                        </Box>
                    )}
                    <Button
                        type="submit"
                        variant="contained"
                        fullWidth
                        loading={isSubmitting}
                        loadingPosition="end"
                        color='secondary'
                        sx={{
                            width: "65%",
                            margin: "auto",
                            borderRadius: 2,
                        }}
                        onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                            e.preventDefault();
                            submitData();
                        }}
                    >
                        Continue
                    </Button>
                </Box>

            </Card>
        </Stack >

    )
};