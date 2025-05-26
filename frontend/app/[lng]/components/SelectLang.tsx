'use client';

import * as React from 'react';
import MenuItem from '@mui/material/MenuItem';
import Select, { SelectChangeEvent } from '@mui/material/Select';
import Box from '@mui/material/Box'

export default function SelectLang() {
    const [lang, setLang] = React.useState('EN');

    const handleChange = (event: SelectChangeEvent) => {
        setLang(event.target.value);
    };

    return (
        <Box sx={{ position: 'relative', top: { xs: 33, md: 50 } }}>
            <Select
                value={lang}
                onChange={handleChange}
                sx={{
                    position: 'absolute',
                    top: '50%',
                    left: '50%',
                    transform: 'translate(-50%, -50%)',
                    bgcolor: 'rgba(255, 255, 255, 0)',
                    borderRadius: '25em',
                    color: 'text.secondary',
                    border: 'none',
                    '& > *': {
                        color: 'text.secondary',
                        border: 'none'
                    }
                }}
            >
                <MenuItem value={'EN'}>English (UK)</MenuItem>
                <MenuItem value={'HA'}>Hausa</MenuItem>
                <MenuItem value={'AR'}>Arabic</MenuItem>
            </Select>
        </Box>
    );
}
