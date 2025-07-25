"use client"

import {
    Box,
    Container,
    Grid,
    Typography,
} from "@mui/material"
import Button from '@mui/material/Button';
import AccountIcon from "@mui/icons-material/AccountCircle";
import AskInput from "@/components/ask/QuestionInput";
import Link from "@mui/material/Link";
import CategoriesList from "@/components/social/CategoriesList";
import Topics from "@components/social/Topics";
import Description from "@components/social/Description";
import MainContent from "@components/social/main-content";

export default function Home() {
    return (
        <Box component="main" sx={{ flexGrow: 1, px: 1, mt: 2, mb: 1 }}>
            <Grid container spacing={0} sx={{ height: "calc(100vh - 64px)" }}>
                {/* Adjust height based on header */}
                {/* Left Sidebar - Hidden on xs/sm, visible on md and up */}
                <Grid size={3}>
                    <Topics />
                </Grid>
                {/* Main Content - Full width on xs/sm, takes 6/12 on md, 5.5/12 on lg */}
                <Grid size={5.5} sx={{
                    overflowY: "auto", scrollbarWidth: "none", // Firefox
                    '&::-webkit-scrollbar': { display: 'none' }, // Chrome, Safari
                    height: "100%"
                }}>
                    < MainContent />
                </Grid>
                {/* Right Sidebar - Hidden on xs/sm, visible on md and up */}
                <Grid size="grow">
                    <Description />
                </Grid>
            </Grid>
        </Box >
    )
}
