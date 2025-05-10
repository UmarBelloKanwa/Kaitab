'use client';

import { useTheme } from '@mui/material/styles';
import {Typography} from '@mui/material';


export default function Home() {
  const theme = useTheme();
  return (
   <Typography> My Home Page</Typography>
  );
}