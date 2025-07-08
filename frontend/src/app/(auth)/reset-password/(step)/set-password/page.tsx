'use client';

import * as React from 'react';
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import Alert from "@components/auth/ErrAlert";
import Button from '@mui/material/Button';
import { Card, Stack } from '@components/auth/StyledContainers';
import PasswordField from "@components/auth/PasswordField";
import useResetNewPassword from '@hooks/auth/useResetNewPassword';
import AccountCircle from "@mui/icons-material/AccountCircle";
import Chip from '@mui/material/Chip';

export default function ResetNewPasswordPage() {
    const {
        inputsData,
        errors,
        handleSetInputsData,
        submitData,
        isSubmitting,
        passwordRules,
        isConfirmEnabled,
        isDone,
        contact,
        navigateToLogin,
        authT,
        t
    } = useResetNewPassword();
    // Track which field is focused (not needed for validation box logic now)

    const AfterDone = () => (
        <Box
            sx={{ display: "flex", width: { xs: "97%", sm: "85%", md: "85%" }, flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 1, }, pt: 0, m: 3.7, ml: "auto", mr: "auto" }}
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
                    <Chip label={contact?.value} size="medium" sx={{
                        borderRadius: 10,
                        paddingLeft: 1,
                        paddingRight: 1
                    }} />
                </Box>
            </div>

            <Typography
                component="h1"
                variant="h5"
                sx={{ width: '100%' }}
            >
                {t("passwordChanged")}
            </Typography>

            <Typography> {t("changedSucessfully")} </Typography>
            {(errors?.general) && (
                <Alert severity="error"> {errors?.general} </Alert>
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
                    mt: 1
                }}
                onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                    e.preventDefault();
                    navigateToLogin();
                }}
            >
                {t("login")}
            </Button>
        </Box>
    );

    return (
        <Stack sx={{
            opacity: isSubmitting ? 0.5 : 1,
            pointerEvents: isSubmitting ? 'none' : 'auto',
            transition: 'opacity 0.4s ease-in-out',
            mt: 0
        }}>
            <Card variant="outlined" sx={{ ...(isDone ? { m: 0, p: 0, pt: 0, width: "100%" } : { alignItems: "unset" }) }}>
                {isDone ? (<AfterDone />) : (
                    <>
                        <Typography
                            component="h1"
                            variant="h5"
                            sx={{ width: '100%' }}
                        >
                            {t("title")}
                        </Typography>
                        <Typography color="text.secondary"> {t("enterNewToChange")} </Typography>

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
                                label={t("newPasswordLabel")}
                                autoComplete="password"
                                variant="outlined"
                                withIcon={true}
                            />

                            <PasswordField
                                required
                                value={inputsData.confirm}
                                error={!!errors.confirm}
                                helperText={errors.confirm}
                                onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleSetInputsData('confirm', e.target.value)}
                                name="confirm"
                                label={t("reEnterNewPasswordLabel")}
                                autoComplete="password"
                                variant="outlined"
                                withIcon={true}
                                disabled={!isConfirmEnabled}
                                sx={{
                                    opacity: isConfirmEnabled ? 1 : 0.5,
                                    pointerEvents: isConfirmEnabled ? 'auto' : 'none',
                                    transition: 'opacity 0.4s ease-in-out',
                                }}
                            />

                            {/* Show password rules box if user has typed in password and there are rules to show */}
                            {inputsData.password && passwordRules.length > 0 && (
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
                                        {authT("errorMessage.passwordMustContain")}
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
                                {authT("continueButton")}
                            </Button>
                        </Box>
                    </>
                )}
            </Card >
        </Stack >

    )
};