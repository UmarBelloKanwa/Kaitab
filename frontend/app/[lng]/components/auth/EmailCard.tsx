'use client'

import * as React from 'react';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Divider from '@mui/material/Divider';
import TextField from "./TextField";
import Typography from '@mui/material/Typography';
import Stack from '@mui/material/Stack';
import MuiCard from '@mui/material/Card';
import { styled } from '@mui/material/styles';
import Link from '@mui/material/Link';
import AccountCircle from '@mui/icons-material/AccountCircle';
import InputAdornment from '@mui/material/InputAdornment';
import ContinueWithOthersPlatforms from './ContinueWithOthersPlatforms';

const Card = styled(MuiCard)(({ theme }) => ({
  borderRadius: '3em',
  display: 'flex',
  flexDirection: 'column',
  alignSelf: 'center',
  width: '100%',
  padding: theme.spacing(4),
  [theme.breakpoints.down('sm')]: {
    padding: theme.spacing(2.5),
  },
  gap: theme.spacing(2),
  margin: 'auto',
  boxShadow:
    'hsla(220, 30%, 5%, 0.05) 0px 5px 15px 0px, hsla(220, 25%, 10%, 0.05) 0px 15px 35px -5px',
  ...theme.applyStyles('dark', {
    boxShadow:
      'hsla(220, 30%, 5%, 0.5) 0px 5px 15px 0px, hsla(220, 25%, 10%, 0.08) 0px 15px 35px -5px',
  }),
}));

const SignUpContainer = styled(Stack)(({ theme }) => ({
  height: '100%', //'calc((1 - var(--template-frame-height, 0)) * 100dvh)',
  p: { xs: 0, sm: 0, md: theme.spacing(2) },
  [theme.breakpoints.up('md')]: {
    padding: theme.spacing(4),
  },
}));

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
    <SignUpContainer>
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
    </SignUpContainer>
  );
}
