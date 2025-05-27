'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Divider from '@mui/material/Divider';
import TextField from "./TextField";
import Typography from '@mui/material/Typography';
import Link from '@mui/material/Link';
import AccountCircle from '@mui/icons-material/AccountCircle';
import InputAdornment from '@mui/material/InputAdornment';
import ContinueWithOthersPlatforms from './ContinueWithOthersPlatforms';
import { Card, Stack } from './StyledContainers';
import PasswordField from './PasswordField';
import useSignupForm from '../../hooks/auth/useSignupForm';


export default function SignupForm() {
    const { inputsData, errors, handleSetInputsData, handleSetStep, step, steps, submit, isSubmitting, passwordRules } = useSignupForm();
    const isContactStep = step.current === steps.CONTACT;

    return (
        <Stack sx={{
            opacity: isSubmitting ? 0.5 : 1,
            pointerEvents: isSubmitting ? 'none' : 'auto',
            transition: 'opacity 0.4s ease-in-out'
        }
        }>
            <Box
                component="img"
                src="/assets/images/name.png"
                sx={() => ({
                    display: !isContactStep ? 'block' : 'none',
                    width: { xs: '110px', sm: "135px" },
                    height: { xs: '30px', sm: '35px' },
                    m: 'auto',
                    mt: 0,
                    mb: 1,
                })}
            />
            <Card variant="outlined">
                <Typography
                    component="h1"
                    variant="h3"
                    sx={{ width: '100%' }}
                >
                    Create {isContactStep ? 'an' : 'your'} account
                </Typography>
                <Box
                    component="form"
                    color="text.secondary"
                    sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 1 }, }}
                >
                    <TextField
                        required
                        placeholder="Email address or phone number"
                        name="contact"
                        autoComplete="contact"
                        variant="outlined"
                        value={inputsData.contact}
                        error={!!errors.contact}
                        helperText={errors.contact}
                        onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleSetInputsData('contact', e.target.value)}
                        sx={{ display: isContactStep ? 'block' : 'none', mb: 0.5, mt: { xs: 2, sm: 0 } }}
                        slotProps={{
                            inputLabel: {
                                shrink: true,
                            },
                            input: {
                                startAdornment: (
                                    <InputAdornment position="start">
                                        <AccountCircle />
                                    </InputAdornment>
                                ),
                            },
                        }}
                    />

                    <div style={{ display: isContactStep ? 'none' : 'block', textAlign: "center", paddingBottom: 10 }}> Set your password for Kaitab to continue </div>

                    <TextField
                        required
                        disabled
                        value={inputsData.contact}
                        placeholder="Email address or phone number"
                        name="contact"
                        label={inputsData.contact_type === 'email' ? 'Email address' : 'Phone number'}
                        error={!!errors.contact}
                        helperText={errors.contact}
                        variant="outlined"
                        sx={{ display: isContactStep ? 'none' : 'block' }}
                        slotProps={{
                            input: {
                                endAdornment: (
                                    <InputAdornment position="end" onClick={() => handleSetStep(steps.CONTACT)} sx={{ cursor: 'pointer', fontSize: '0.9rem' }}>
                                        <span color="text.primary" > Edit </span>
                                    </InputAdornment>
                                ),
                            },
                        }}
                    />

                    <PasswordField
                        required
                        sx={{ display: isContactStep ? 'none' : 'block' }}
                        value={inputsData.password}
                        onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleSetInputsData('password', e.target.value)}
                        placeholder="•••••••••"
                        name="password"
                        label="Password"
                        autoComplete="password"
                        variant="outlined"
                        withIcon={true}
                    />

                    {((!isContactStep && passwordRules.length > 0) && (inputsData.password.length > 0)) && (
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
                            submit();
                        }}
                    >
                        Continue
                    </Button>
                    {isContactStep && (
                        <Box sx={{ display: { xs: 'block', sm: 'block', md: 'none' }, mt: 0 }}>
                            <Divider>
                                <Typography sx={{ color: 'text.secondary' }}>or</Typography>
                            </Divider>
                            <ContinueWithOthersPlatforms />
                        </Box>
                    )}
                </Box>

                <Divider>
                    <Typography sx={{ color: 'text.secondary' }}>or</Typography>
                </Divider>
                <Typography sx={{ textAlign: 'center' }}>
                    Already have an account? &nbsp; {' '}
                    <Link
                        href="/material-ui/getting-started/templates/sign-in/"
                        variant="body2"
                        sx={{ alignSelf: 'center', }}
                    >
                        Sign in
                    </Link>
                </Typography>
            </Card>
        </Stack >
    )
}