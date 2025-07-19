'use client';

import MuiCard from '@mui/material/Card';
import MuiStack from '@mui/material/Stack';
import { styled } from '@mui/material/styles';


export const Card = styled(MuiCard)(({ theme }) => ({
    borderRadius: '3em',
    display: 'flex',
    flexDirection: 'column',
    alignSelf: 'center',
    alignItems: 'center',
    width: '100%',
    bgcolor: "background.paper",
    padding: theme.spacing(4),
    [theme.breakpoints.down('sm')]: {
        padding: theme.spacing(2.5),
    },
    gap: theme.spacing(2),
    margin: 'auto',
    ...theme.applyStyles('light', {
        border: "1px solid rgba(6, 16, 61, 0.39)",
    }),
    boxShadow:
        'hsla(220, 30%, 5%, 0.05) 0px 5px 15px 0px, hsla(220, 25%, 10%, 0.05) 0px 15px 35px -5px',
    ...theme.applyStyles('dark', {
        boxShadow:
            'hsla(220, 30%, 5%, 0.5) 0px 5px 15px 0px, hsla(220, 25%, 10%, 0.08) 0px 15px 35px -5px',
    }),
}));

export const Stack = styled(MuiStack)(({ theme }) => ({
    height: '100%', //'calc((1 - var(--template-frame-height, 0)) * 100dvh)',
    p: { xs: 0, sm: 0, md: theme.spacing(2) },
    [theme.breakpoints.up('md')]: {
        padding: theme.spacing(4),
    },
    bgcolor: "background.paper"
}));
