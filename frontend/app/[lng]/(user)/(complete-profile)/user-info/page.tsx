'use client';

import * as React from 'react';
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import Button from '@mui/material/Button';
import TextField from "@components/auth/TextField";
import { Card, Stack } from '@components/auth/StyledContainers';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { DesktopDatePicker } from "@mui/x-date-pickers/DesktopDatePicker";
import { AdapterDayjs } from "@mui/x-date-pickers/AdapterDayjs";
import Autocomplete from '@mui/material/Autocomplete';
import FormControl from '@mui/material/FormControl';
import PermContactCalendarIcon from "@mui/icons-material/PermContactCalendar";
import InputAdornment from '@mui/material/InputAdornment';
import PersonIcon from "@mui/icons-material/Person";
import SupervisedUserCircleIcon from "@mui/icons-material/AccountCircle";
import useUserInfoPage from '@app/hooks/user/useUserInfo';
import Alert from '@components/auth/ErrAlert';

export default function userInfo() {
    const {
        errors,
        userInfo,
        handleSetUserInfo,
        isSubmitting,
        handleSubmit,
        professionOptions
    } = useUserInfoPage();

    const capitalize = (str: string) => str.charAt(0).toUpperCase() + str.slice(1)

    return (
        <Stack sx={{
            opacity: isSubmitting ? 0.5 : 1,
            pointerEvents: isSubmitting ? 'none' : 'auto',
            transition: 'opacity 0.4s ease-in-out',
            mt: 0
        }}>
            <Card variant="outlined" sx={{ pb: 3 }}>
                <Typography
                    component="h1"
                    variant="h3"
                    sx={{ width: '100%', mb: { xs: 2, sm: 2, md: 1 }, mt: { xs: 2, sm: 1, md: 0 } }}
                >
                    Tell us about you
                </Typography>
                {(errors?.general) && (
                    <Alert severity="error" sx={{ textAlign: 'left' }}> {errors?.general} </Alert>
                )}
                <Box
                    component="form"
                    color="text.secondary"
                    sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1.5, md: 1 }, }}
                >
                    <TextField
                        required
                        name="fullName"
                        label={"Full name"}
                        placeholder='Your full name'
                        variant="outlined"
                        value={userInfo.fullName}
                        onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleSetUserInfo('fullName', e.target.value)}
                        error={!!errors.fullName}
                        helperText={errors.fullName}
                        slotProps={{
                            input: {
                                startAdornment: (
                                    <InputAdornment position="start">
                                        <PersonIcon />
                                    </InputAdornment>
                                ),
                            }
                        }}
                    />
                    <LocalizationProvider dateAdapter={AdapterDayjs}>
                        <DesktopDatePicker
                            label={"Date of birth"}
                            sx={{ width: '100%', borderRadius: "0.7em", }}
                            onChange={(value) => handleSetUserInfo('birthDate', String(value))}
                            //maxDate={new Date()}
                            slotProps={{
                                textField: {
                                    fullWidth: true,
                                    required: true,
                                    error: !!errors.birthDate,
                                    helperText: errors.birthDate,
                                    InputProps: {
                                        startAdornment: (
                                            <InputAdornment position="start">
                                                <PermContactCalendarIcon />
                                            </InputAdornment>
                                        ),
                                    }
                                }
                            }}
                        />
                    </LocalizationProvider>

                    <FormControl fullWidth >
                        <Autocomplete
                            options={professionOptions}
                            autoHighlight
                            value={userInfo.profession}
                            getOptionLabel={(option) => capitalize(option)}
                            onChange={(_, v) => handleSetUserInfo('profession', String(v))}
                            renderOption={(props, option) => {
                                const { key, ...optionProps } = props;
                                return (
                                    <Box
                                        key={key}
                                        component="li"
                                        {...optionProps}
                                    >
                                        {capitalize(option)}
                                    </Box>
                                );
                            }}
                            disableClearable
                            renderInput={(params) => (
                                <TextField
                                    {...params}
                                    required
                                    placeholder='Your profession'
                                    label="Profession"
                                    error={!!errors.profession}
                                    helperText={errors.profession}
                                    slotProps={{
                                        input: {
                                            ...params.InputProps,
                                            startAdornment: (
                                                <InputAdornment position="start">
                                                    <SupervisedUserCircleIcon />
                                                </InputAdornment>
                                            ),
                                        },
                                        htmlInput: {
                                            ...params.inputProps,
                                            autoComplete: 'new-password', // disable autocomplete and autofill
                                        },
                                    }}
                                />
                            )}
                        />
                    </FormControl>
                    <Typography component="p" variant='caption'>
                        By clicking "Continue", you agree to our Terms and have read our Privacy Policy.
                    </Typography>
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
                            handleSubmit();
                        }}
                    >
                        Continue
                    </Button>
                </Box>
            </Card>
        </Stack>
    );
};