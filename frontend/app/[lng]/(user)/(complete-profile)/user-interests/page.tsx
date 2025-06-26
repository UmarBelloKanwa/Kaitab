"use client"

import * as React from "react";
import useUserInterests, { interestCategories } from "@hooks/user/useUserInterests";
import Box from "@mui/material/Box";
import Paper from "@mui/material/Paper";
import Typography from "@mui/material/Typography";
import Chip from "@mui/material/Chip";
import InputAdornment from "@mui/material/InputAdornment";
import Stack from "@mui/material/Stack";
import Grid from "@mui/material/Grid";
import { Search as SearchIcon, Close as CloseIcon, ExpandMore as ExpandMoreIcon } from "@mui/icons-material";
import TextField from "@components/auth/TextField";
import * as Cus from '@components/auth/StyledContainers';
import Button from "@mui/material/Button";

interface InterestSelectorProps {
    onInterestsChange?: (interests: string[]) => void
    maxSelections?: number
    placeholder?: string
}

export default function UserInterestsPage({
    onInterestsChange,
    maxSelections = 15,
    placeholder = "Search interests...",
}: InterestSelectorProps) {
    const {
        selectedInterests,
        setSelectedInterests,
        searchTerm,
        setSearchTerm,
        expandedCategories,
        setExpandedCategories,
        allInterests,
        filteredCategories,
        handleAddInterest,
        handleRemoveInterest,
        handleSearchChange,
        handleClearSearch,
        handleAccordionChange,
    } = useUserInterests({ maxSelections });

    // Call onInterestsChange when selectedInterests changes
    React.useEffect(() => {
        if (onInterestsChange) onInterestsChange(selectedInterests);
    }, [selectedInterests, onInterestsChange]);

    return (
        <Cus.Stack>
            <Cus.Card variant="outlined" sx={{ pb: 3 }} >
                <Typography
                    component="h1"
                    variant="h3"
                    sx={{ width: '100%', mb: { xs: 2, sm: 2, md: 1 }, mt: { xs: 2, sm: 1, md: 0 } }}
                >
                    Choose your interests
                </Typography>
                <Box
                    sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1, md: 0 }, width: "100%" }}
                >

                    {/* Search Field */}
                    <TextField
                        fullWidth
                        variant="outlined"
                        placeholder={placeholder}
                        value={searchTerm}
                        onChange={handleSearchChange}
                        InputProps={{
                            startAdornment: (
                                <InputAdornment position="start">
                                    <SearchIcon color="action" />
                                </InputAdornment>
                            ),
                            endAdornment: searchTerm && (
                                <InputAdornment position="end">
                                    <CloseIcon color="action" sx={{ cursor: "pointer" }} onClick={handleClearSearch} />
                                </InputAdornment>
                            ),
                        }}
                        sx={{ mb: 0, borderRadius: "70em" }}

                    />

                    <Typography
                        variant="caption"
                        color="text.secondary"
                        sx={{
                            textAlign: "center",
                        }}
                    >
                        Select up to {maxSelections} interests that match your preferences
                    </Typography>
                    {/* Selected Interests */}
                    {selectedInterests.length > 0 && (
                        <Cus.Card variant="outlined" sx={{ p: "auto", pt: 1, pb: 1, borderRadius: "1.5em" }}>
                            <Typography
                                component="h1"
                                variant="h3"
                                sx={{
                                    fontSize: "17px",
                                    m: 0
                                }}
                            >
                                Selected Interests ({selectedInterests.length}/{maxSelections})
                            </Typography>
                            <Stack direction="row" spacing={1} sx={{ flexWrap: "wrap", gap: 1 }}>
                                {selectedInterests.map((interest) => (
                                    <Chip
                                        key={interest}
                                        label={interest}
                                        onDelete={() => handleRemoveInterest(interest)}
                                        color="primary"
                                        variant="filled"
                                        sx={{
                                            fontWeight: 500,
                                            "& .MuiChip-deleteIcon": {
                                                color: "primary.contrastText",
                                            },
                                        }}
                                    />
                                ))}
                            </Stack>
                        </Cus.Card>
                    )}

                    {/* Selection Limit Warning */}
                    {selectedInterests.length >= maxSelections && (
                        <Paper
                            elevation={0}
                            sx={{ p: 2, mt: 0, bgcolor: "warning.50", border: "1px solid", borderColor: "warning.200" }}
                        >
                            <Typography color="warning.main" variant="body2" sx={{ fontWeight: 500 }}>
                                You've reached the maximum number of selections ({maxSelections}). Remove some interests to add new ones.
                            </Typography>
                        </Paper>
                    )}

                    {Object.keys(filteredCategories).length === 0 ? (
                        <Cus.Card>
                            <Typography color="text.secondary">
                                {searchTerm ? "No interests found matching your search." : "All interests have been selected!"}
                            </Typography>
                        </Cus.Card>
                    ) : (
                        <Cus.Card variant="outlined" sx={{
                            pt: 2,
                            borderRadius: "0.5em",
                            boxShadow: "0 0 0px",
                            height: "55vh",
                            overflowY: "scroll",
                            pb: 1,
                            scrollbarWidth: 'thin',             // Firefox
                            '&::-webkit-scrollbar': {
                                width: '6px',                     // Width of the scrollbar
                            },
                            '&::-webkit-scrollbar-thumb': {
                                backgroundColor: '#888',          // Thumb color
                                borderRadius: '3px',
                            },
                            '&::-webkit-scrollbar-thumb:hover': {
                                backgroundColor: '#555',          // On hover
                            },
                        }}>
                            {Object.entries(filteredCategories).map(([category, interests]) => (
                                <Box key={category} sx={{ display: "grid", mb: 2 }}>
                                    <Typography
                                        variant="caption"
                                        sx={{
                                            textAlign: "left",
                                            color: "primary.main",
                                        }}
                                    >
                                        {category}
                                    </Typography>
                                    <Grid container spacing={1}>
                                        {interests.map((interest) => (
                                            <Grid key={interest}>
                                                <Chip
                                                    label={interest}
                                                    onClick={() => handleAddInterest(interest)}
                                                    variant="outlined"
                                                    disabled={selectedInterests.length >= maxSelections}
                                                    sx={{
                                                        cursor: selectedInterests.length >= maxSelections ? "not-allowed" : "pointer",
                                                        transition: "all 0.2s ease-in-out",
                                                        "&:hover": {
                                                            bgcolor: selectedInterests.length >= maxSelections ? "transparent" : "primary.50",
                                                            borderColor: selectedInterests.length >= maxSelections ? "grey.300" : "primary.main",
                                                            transform: selectedInterests.length >= maxSelections ? "none" : "translateY(-1px)",
                                                            boxShadow: selectedInterests.length >= maxSelections ? "none" : 1,
                                                        },
                                                        "&.Mui-disabled": {
                                                            opacity: 0.5,
                                                        },
                                                    }}
                                                />
                                            </Grid>
                                        ))}
                                    </Grid>
                                </Box>
                            ))}
                        </Cus.Card>
                    )}
                    <Button
                        type="submit"
                        variant="contained"
                        fullWidth
                        loadingPosition="end"
                        color='secondary'
                        sx={{
                            width: "65%",
                            margin: "auto",
                            borderRadius: 2,
                        }}
                        onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                            e.preventDefault();
                        }}
                    >
                        Continue
                    </Button>
                </Box>

            </Cus.Card>
        </Cus.Stack>
    )
}
