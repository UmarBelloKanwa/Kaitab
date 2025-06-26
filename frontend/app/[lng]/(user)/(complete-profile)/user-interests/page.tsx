"use client"

import type React from "react"
import { useState, useMemo } from "react"
import {
    Box,
    Chip,
    Typography,
    Paper,
    InputAdornment,
    Stack,
} from "@mui/material"
import Grid from "@mui/material/Grid"
import { Search as SearchIcon, Close as CloseIcon, ExpandMore as ExpandMoreIcon } from "@mui/icons-material";
import TextField from "@components/auth/TextField";
import * as Cus from '@components/auth/StyledContainers';
import Button from "@mui/material/Button";

// Interests organized by categories
const interestCategories = {
    "Technology & Programming": [
        "Technology",
        "Programming",
        "Web Development",
        "Mobile Development",
        "Artificial Intelligence",
        "Machine Learning",
        "Data Science",
        "Cybersecurity",
        "Software Engineering",
        "Cloud Computing",
        "DevOps",
        "Blockchain",
    ],
    "Arts & Creativity": [
        "Photography",
        "Art",
        "Painting",
        "Drawing",
        "Writing",
        "Literature",
        "Design",
        "Architecture",
        "Interior Design",
        "Fashion",
        "Crafts",
        "DIY",
    ],
    "Sports & Fitness": [
        "Fitness",
        "Yoga",
        "Running",
        "Sports",
        "Football",
        "Basketball",
        "Tennis",
        "Swimming",
        "Hiking",
        "Cycling",
        "Martial Arts",
        "Rock Climbing",
    ],
    "Music & Entertainment": [
        "Music",
        "Guitar",
        "Piano",
        "Singing",
        "Dancing",
        "Movies",
        "Gaming",
        "Theater",
        "Comedy",
        "Podcasts",
        "Streaming",
        "Board Games",
    ],
    "Travel & Nature": [
        "Travel",
        "Camping",
        "Nature",
        "Gardening",
        "Wildlife",
        "Adventure",
        "Backpacking",
        "Road Trips",
        "Cultural Exploration",
        "Food Tourism",
        "Eco Tourism",
    ],
    "Business & Finance": [
        "Entrepreneurship",
        "Business",
        "Marketing",
        "Finance",
        "Investment",
        "Real Estate",
        "Startups",
        "Leadership",
        "Networking",
        "E-commerce",
        "Consulting",
    ],
    "Health & Wellness": [
        "Health",
        "Nutrition",
        "Meditation",
        "Mindfulness",
        "Mental Health",
        "Wellness",
        "Alternative Medicine",
        "Therapy",
        "Self Care",
        "Life Coaching",
    ],
    "Education & Learning": [
        "Education",
        "Teaching",
        "Learning",
        "Languages",
        "History",
        "Science",
        "Physics",
        "Chemistry",
        "Biology",
        "Mathematics",
        "Psychology",
        "Philosophy",
    ],
    "Food & Cooking": [
        "Cooking",
        "Baking",
        "Food",
        "Wine",
        "Coffee",
        "Vegetarian",
        "Vegan",
        "International Cuisine",
        "Food Photography",
        "Restaurant Reviews",
    ],
    "Lifestyle & Hobbies": [
        "Reading",
        "Books",
        "Pets",
        "Collecting",
        "Volunteering",
        "Community Service",
        "Home Improvement",
        "Minimalism",
        "Sustainability",
        "Personal Development",
    ],
}

interface InterestSelectorProps {
    onInterestsChange?: (interests: string[]) => void
    maxSelections?: number
    placeholder?: string
}

export default function InterestSelector({
    onInterestsChange,
    maxSelections = 15,
    placeholder = "Search interests...",
}: InterestSelectorProps) {
    const [selectedInterests, setSelectedInterests] = useState<string[]>([])
    const [searchTerm, setSearchTerm] = useState("")
    const [expandedCategories, setExpandedCategories] = useState<string[]>(Object.keys(interestCategories))

    // Get all interests as a flat array
    const allInterests = useMemo(() => {
        return Object.values(interestCategories).flat()
    }, [])

    // Filter categories and interests based on search term
    const filteredCategories = useMemo(() => {
        if (!searchTerm) {
            // Return all categories with their interests (excluding selected ones)
            return Object.entries(interestCategories).reduce(
                (acc, [category, interests]) => {
                    const availableInterests = interests.filter((interest) => !selectedInterests.includes(interest))
                    if (availableInterests.length > 0) {
                        acc[category] = availableInterests
                    }
                    return acc
                },
                {} as Record<string, string[]>,
            )
        }

        // Filter based on search term
        return Object.entries(interestCategories).reduce(
            (acc, [category, interests]) => {
                const matchingInterests = interests.filter(
                    (interest) =>
                        interest.toLowerCase().includes(searchTerm.toLowerCase()) && !selectedInterests.includes(interest),
                )
                if (matchingInterests.length > 0) {
                    acc[category] = matchingInterests
                }
                return acc
            },
            {} as Record<string, string[]>,
        )
    }, [searchTerm, selectedInterests])

    // Handle adding an interest
    const handleAddInterest = (interest: string) => {
        if (selectedInterests.length >= maxSelections) return

        const newInterests = [...selectedInterests, interest]
        setSelectedInterests(newInterests)
        onInterestsChange?.(newInterests)
    }

    // Handle removing an interest
    const handleRemoveInterest = (interest: string) => {
        const newInterests = selectedInterests.filter((item) => item !== interest)
        setSelectedInterests(newInterests)
        onInterestsChange?.(newInterests)
    }

    // Handle search input change
    const handleSearchChange = (event: React.ChangeEvent<HTMLInputElement>) => {
        setSearchTerm(event.target.value)
        // Expand all categories when searching
        if (event.target.value) {
            setExpandedCategories(Object.keys(filteredCategories))
        }
    }

    // Clear search
    const handleClearSearch = () => {
        setSearchTerm("")
        setExpandedCategories(Object.keys(interestCategories))
    }

    // Handle accordion expansion
    const handleAccordionChange = (category: string) => (event: React.SyntheticEvent, isExpanded: boolean) => {
        setExpandedCategories((prev) => (isExpanded ? [...prev, category] : prev.filter((cat) => cat !== category)))
    }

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
                    sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: { sm: 1, md: 0 }, }}
                >
                    <Typography
                        variant="caption"
                        color="text.secondary"
                        sx={{
                            textAlign: "center",
                        }}
                    >
                        Select up to {maxSelections} interests that match your preferences
                    </Typography>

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
                        sx={{ mb: 1, borderRadius: "70em" }}

                    />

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
                                            <Grid item key={interest}>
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
