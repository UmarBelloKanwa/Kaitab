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

export default function EmailCard({ isLogin }: { isLogin?: boolean }) {
  const [emailError, setEmailError] = React.useState(false);
  const [emailErrorMessage, setEmailErrorMessage] = React.useState('');
  const [passwordError, setPasswordError] = React.useState(false);
  const [passwordErrorMessage, setPasswordErrorMessage] = React.useState('');
  const [nameError, setNameError] = React.useState(false);
  const [nameErrorMessage, setNameErrorMessage] = React.useState('');

  const validateInputs = () => {
    const email = document.getElementById('email') as HTMLInputElement;

    let isValid = true;

    if (!email.value || !/\S+@\S+\.\S+/.test(email.value)) {
      setEmailError(true);
      setEmailErrorMessage('Please enter a valid email address.');
      isValid = false;
    } else {
      setEmailError(false);
      setEmailErrorMessage('');
    }

    return isValid;
  };

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    if (nameError || emailError || passwordError) {
      event.preventDefault();
      return;
    }
    const data = new FormData(event.currentTarget);
    console.log({
      email: data.get('email'),
    });
  };

  return (
    <Stack>
      <Card variant="outlined">
        <Typography
          component="h1"
          variant="h4"
          sx={{ width: '100%', fontSize: 'clamp(2rem, 10vw, 2.15rem)' }}
        >
          Sign {isLogin ? 'in' : 'up'}
        </Typography>
        <Box
          component="form"
          onSubmit={handleSubmit}
          sx={{ display: 'flex', flexDirection: 'column', gap: { xs: 2, sm: 5, md: 5 }, p: 0, }}
        >

          <TextField
            required
            placeholder="Email address or phone number"
            name="contact"
            autoComplete="contact"
            variant="outlined"
            error={emailError}
            helperText={emailErrorMessage}
            color={passwordError ? 'error' : 'primary'}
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

          <Button
            type="submit"
            variant="contained"
            onClick={validateInputs}
            color='secondary'
            sx={{
              width: "50%",
              margin: "auto",
              borderRadius: 2,
            }}

          >
            Continue
          </Button>
          <Box sx={{ display: { xs: 'block', sm: 'block', md: 'none' }, mt: 0 }}>
            <Divider>
              <Typography sx={{ color: 'text.secondary' }}>or</Typography>
            </Divider>
            <ContinueWithOthersPlatforms />
          </Box>
        </Box>

        <Divider>
          <Typography sx={{ color: 'text.secondary' }}>or</Typography>
        </Divider>
        <Typography sx={{ textAlign: 'center' }}>
          {isLogin ? "You don't" : 'Already'} have an account? &nbsp; {' '}
          <Link
            href="/material-ui/getting-started/templates/sign-in/"
            variant="body2"
            sx={{ alignSelf: 'center', }}
          >
            Sign {isLogin ? 'up' : 'in'}
          </Link>
        </Typography>
      </Card>
    </Stack>
  );
}