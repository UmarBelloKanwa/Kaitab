'use client';

import * as React from "react";
import useUserInterests from "@hooks/user/useUserInterests";
import Box from "@mui/material/Box";
import Paper from "@mui/material/Paper";
import Typography from "@mui/material/Typography";
import Chip from "@mui/material/Chip";
import InputAdornment from "@mui/material/InputAdornment";
import Stack from "@mui/material/Stack";
import Grid from "@mui/material/Grid";
import { Search as SearchIcon, Close as CloseIcon } from "@mui/icons-material";
import TextField from "@components/auth/TextField";
import * as Cus from '@components/auth/StyledContainers';
import Button from "@mui/material/Button";
import Alert from '@components/auth/ErrAlert';
import { useTranslations } from "next-intl";

// Optional props (if passed via props in future)
const maxSelections = 15;

export default function UserInterestsPage() {
    const t = useTranslations("user.userInterests");
    const {
        loadingInterest,
        selectedInterests,
        searchTerm,
        expandedCategories,
        allInterests,
        filteredCategories,
        handleAddInterest,
        handleRemoveInterest,
        handleSearchChange,
        handleClearSearch,
        handleAccordionChange,
        errors,
        submitInterests,
        isSubmitting,
    } = useUserInterests({ maxSelections });

    return (
        <Cus.Stack sx={{
            opacity: isSubmitting ? 0.5 : 1,
            pointerEvents: isSubmitting ? 'none' : 'auto',
            transition: 'opacity 0.4s ease-in-out',
            mt: 0
        }}>
            <Cus.Card variant="outlined" sx={{ pb: 3 }}>
                <Typography
                    component="h1"
                    variant="h4"
                    sx={{ width: '100%', mb: { xs: 2, sm: 2, md: 1 }, mt: { xs: 2, sm: 1, md: 0 } }}
                >
                    {t("title")}
                </Typography>
                {(errors?.general) && (
                    <Alert severity="error" sx={{ textAlign: 'left' }}> {errors?.general} </Alert>
                )}
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1, md: 0 }, width: "100%" }}>
                    {/* Search Field */}
                    <TextField
                        fullWidth
                        variant="outlined"
                        placeholder={t("searchInputPlaceholder")}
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
                                    <CloseIcon
                                        color="action"
                                        sx={{ cursor: "pointer" }}
                                        onClick={handleClearSearch}
                                    />
                                </InputAdornment>
                            ),
                        }}
                        sx={{ mb: 0, borderRadius: "70em" }}
                    />

                    <Typography variant="caption" color="text.secondary" sx={{ textAlign: "center" }}>
                        {t("selectUpto")} {maxSelections} {t("interestMatchPreference")}
                    </Typography>

                    {/* Selected Interests */}
                    {selectedInterests.length > 0 && (
                        <Cus.Card variant="outlined" sx={{ pt: 1, pb: 1, borderRadius: "1em" }}>
                            <Typography component="h1" variant="h3" sx={{ fontSize: "17px", m: 0 }}>
                                {t("selectedInterests")}  ({selectedInterests.length}/{maxSelections})
                            </Typography>
                            <Stack direction="row" spacing={1} sx={{ flexWrap: "wrap", gap: 1 }}>
                                {selectedInterests.map((interest) => (
                                    <Chip
                                        key={interest.id}
                                        label={interest.name}
                                        onDelete={() => handleRemoveInterest(interest.id)}
                                        color="primary"
                                        variant="filled"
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
                                {t("reachedMaxSelections")} ({maxSelections}). {t("removeSomeToAdd")}
                            </Typography>
                        </Paper>
                    )}

                    {/* Interest List */}
                    {Object.keys(filteredCategories).length === 0 ? (
                        <Cus.Card variant="outlined" sx={{ p: 1, borderRadius: "1em" }}>
                            {loadingInterest ? (
                                <Typography color="text.secondary">Loading interests...</Typography>
                            ) : (
                                <Typography color="text.secondary">
                                    {searchTerm ? t("NoInterestFoundMatch") : t("allHaveSelected")}
                                </Typography>
                            )}
                        </Cus.Card>
                    ) : (
                        <Cus.Card
                            variant="outlined"
                            sx={{
                                pt: 2,
                                borderRadius: "0.5em",
                                height: "55vh",
                                overflowY: "scroll",
                                pb: 1,
                                scrollbarWidth: 'thin',
                                '&::-webkit-scrollbar': {
                                    width: '6px',
                                },
                                '&::-webkit-scrollbar-thumb': {
                                    backgroundColor: '#888',
                                    borderRadius: '3px',
                                },
                                '&::-webkit-scrollbar-thumb:hover': {
                                    backgroundColor: '#555',
                                },
                            }}
                        >
                            {Object.entries(filteredCategories).map(([category, interests]) => (
                                <Box key={category} sx={{ display: "grid", mb: 2 }}>
                                    <Typography variant="caption" sx={{ textAlign: "left", color: "primary.main" }}>
                                        {category}
                                    </Typography>
                                    <Grid container spacing={1}>
                                        {interests.map((interest) => (
                                            <Grid key={interest.id}>
                                                <Chip
                                                    label={interest.name}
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
                        disabled={selectedInterests.length === 0 || isSubmitting}
                        loading={isSubmitting}
                        loadingPosition="end"
                        color="secondary"
                        sx={{
                            width: "65%",
                            margin: "auto",
                            borderRadius: 2,
                        }}
                        onClick={(e: React.MouseEvent<HTMLButtonElement>) => {
                            e.preventDefault();
                            submitInterests();
                        }}
                    >
                        {t("continueButton")}
                    </Button>
                </Box>
            </Cus.Card>
        </Cus.Stack>
    );
}