'use client';

import * as React from "react";
import useUserTopics from "@hooks/user/useUserTopics";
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

export default function UserTopicsPage() {
    const t = useTranslations("user.userTopics");
    const {
        loadingTopic,
        selectedTopics,
        searchTerm,
        expandedCategories,
        allTopics,
        filteredCategories,
        handleAddTopic,
        handleRemoveTopic,
        handleSearchChange,
        handleClearSearch,
        handleAccordionChange,
        errors,
        submitTopics,
        isSubmitting,
    } = useUserTopics({ maxSelections });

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
                        {t("selectUpto")} {maxSelections} {t("topicMatchPreference")}
                    </Typography>

                    {/* Selected Topics */}
                    {selectedTopics.length > 0 && (
                        <Cus.Card variant="outlined" sx={{ pt: 1, pb: 1, borderRadius: "1em" }}>
                            <Typography component="h1" variant="h3" sx={{ fontSize: "17px", m: 0 }}>
                                {t("selectedTopics")}  ({selectedTopics.length}/{maxSelections})
                            </Typography>
                            <Stack direction="row" spacing={1} sx={{ flexWrap: "wrap", gap: 1 }}>
                                {selectedTopics.map((topic) => (
                                    <Chip
                                        key={topic.id}
                                        label={topic.name}
                                        onDelete={() => handleRemoveTopic(topic.id)}
                                        color="primary"
                                        variant="filled"
                                    />
                                ))}
                            </Stack>
                        </Cus.Card>
                    )}

                    {/* Selection Limit Warning */}
                    {selectedTopics.length >= maxSelections && (
                        <Paper
                            elevation={0}
                            sx={{ p: 2, mt: 0, bgcolor: "warning.50", border: "1px solid", borderColor: "warning.200" }}
                        >
                            <Typography color="warning.main" variant="body2" sx={{ fontWeight: 500 }}>
                                {t("reachedMaxSelections")} ({maxSelections}). {t("removeSomeToAdd")}
                            </Typography>
                        </Paper>
                    )}

                    {/* Topic List */}
                    {Object.keys(filteredCategories).length === 0 ? (
                        <Cus.Card variant="outlined" sx={{ p: 1, borderRadius: "1em" }}>
                            {loadingTopic ? (
                                <Typography color="text.secondary">Loading topics...</Typography>
                            ) : (
                                <Typography color="text.secondary">
                                    {searchTerm ? t("NoTopicFoundMatch") : t("noTopics")}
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
                            {Object.entries(filteredCategories).map(([category, topics]) => (
                                <Box key={category} sx={{ display: "grid", mb: 2 }}>
                                    <Typography variant="caption" sx={{ textAlign: "left", color: "primary.main" }}>
                                        {category}
                                    </Typography>
                                    <Grid container spacing={1}>
                                        {topics.map((topic) => (
                                            <Grid key={topic.id}>
                                                <Chip
                                                    label={topic.name}
                                                    onClick={() => handleAddTopic(topic)}
                                                    variant="outlined"
                                                    disabled={selectedTopics.length >= maxSelections}
                                                    sx={{
                                                        cursor: selectedTopics.length >= maxSelections ? "not-allowed" : "pointer",
                                                        transition: "all 0.2s ease-in-out",
                                                        "&:hover": {
                                                            bgcolor: selectedTopics.length >= maxSelections ? "transparent" : "primary.50",
                                                            borderColor: selectedTopics.length >= maxSelections ? "grey.300" : "primary.main",
                                                            transform: selectedTopics.length >= maxSelections ? "none" : "translateY(-1px)",
                                                            boxShadow: selectedTopics.length >= maxSelections ? "none" : 1,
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
                        disabled={selectedTopics.length === 0 || isSubmitting}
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
                            submitTopics();
                        }}
                    >
                        {t("continueButton")}
                    </Button>
                </Box>
            </Cus.Card>
        </Cus.Stack>
    );
}