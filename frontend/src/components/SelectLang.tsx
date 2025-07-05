'use client';

import * as React from 'react';
import MenuItem from '@mui/material/MenuItem';
import Select, { SelectChangeEvent } from '@mui/material/Select';
import Box from '@mui/material/Box';

export default function SelectLang() {
    const [lang, setLang] = React.useState('EN');

    const handleChange = (event: SelectChangeEvent) => {
        setLang(event.target.value);
    };

    return (
        <Box sx={{ width: '100%', alignSelf: 'flex-start', mt: { xs: 0, sm: 1, md: 1 }, mb: 1, p: 0 }}>
            <Select
                value={lang}
                onChange={handleChange}
                variant="outlined"
                sx={{
                    color: 'text.secondary',
                    fontSize: "small",
                    // Hide border
                    '& .MuiSelect-icon': {
                        display: 'none',
                    },
                    '& .MuiOutlinedInput-notchedOutline': {
                        border: 'none',
                    },
                    '&:hover .MuiOutlinedInput-notchedOutline': {
                        border: 'none',
                    },
                    '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
                        border: 'none',
                    },
                    "& > *": {
                        fontSize: "small",
                    }
                }}
            >
                <MenuItem value={'EN'}>English (UK)</MenuItem>
            </Select>
        </Box>
    );
}
