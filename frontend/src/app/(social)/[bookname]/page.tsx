"use client"

import * as React from "react"
import Chip from "@mui/material/Chip";
import Paper from "@mui/material/Paper";
import Box from "@mui/material/Box";
import Tabs from "@mui/material/Tabs";
import Tab from "@mui/material/Tab";
import Typography from "@mui/material/Typography";
import NotificationsIcon from "@mui/icons-material/Notifications"
import Container from '@mui/material/Container';
import AccountCircle from '@mui/icons-material/AccountCircle';
import Grid from "@mui/material/Grid";
import TableOfContents from "@components/social/TableOfContent";
import MainContent from "@components/social/Chapter";

export default function BookPage() {
    const [value, setValue] = React.useState(0);

    const handleChange = (event: React.SyntheticEvent, newValue: number) => {
        setValue(newValue)
    }


    return (
        <Container maxWidth={false} disableGutters sx={{ mt: 1, width: "100%" }}>
            <Container >

                {/* Banner Image */}
                <Box sx={{
                    bgcolor: "background.paper", width: "100%",
                    height: { xs: 200, md: 211, }, overflow: "hidden",
                    border: "1px solid rgba(33, 19, 116, 0.3)",
                    mt: 1, borderRadius: 3,
                }}>
                    {/* <Image
                        src="/images/y-combinator-banner.png"
                        alt="Y Combinator Channel Banner"
                        width={1920}
                        height={300}
                        style={{ width: "100%", height: "100%", objectFit: "cover" }}
                        priority
                    /> */}
                </Box>

                {/* Channel Header */}
                <Box
                    sx={{
                        display: "flex",
                        flexDirection: { xs: "column", md: "row" },
                        alignItems: { xs: "flex-start", md: "center" },
                        gap: { xs: 2, md: 3 },
                        width: "93%",
                        m: "auto",
                        mt: 1.5,
                    }}
                >
                    <Box
                        sx={{
                            width: { xs: 96, md: 170 },
                            height: { xs: 96, md: 170 },
                            mt: 0,
                            bgcolor: "background.paper",
                            border: "1px solid rgba(33, 19, 116, 0.3)", borderRadius: "10%"
                        }}
                    >
                        {/* <Image
                                    src="/images/y-combinator-banner.png"
                                    alt="Y Combinator Channel Banner"
                                    width={1920}
                                    height={300}
                                    style={{ width: "100%", height: "100%", objectFit: "cover" }}
                                    priority
                            /> */}
                    </Box>
                    <Box sx={{ flex: 1, display: "flex", flexDirection: "column", gap: 0 }}>
                        <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                            <Typography
                                variant="h4"
                                component="h1"
                                sx={{ fontWeight: "bold", fontSize: { xs: "1.5rem", md: "2rem", lg: "2.25rem" } }}
                            >
                                Atomic Habits
                            </Typography>
                        </Box>

                        <Typography variant="caption" sx={{ color: "grey.400", mb: 0.7 }}> Personal development | Psychology </Typography>
                        <Typography variant="caption" sx={{ color: "grey.400", mb: 1 }}>
                            <Chip
                                component="span"
                                avatar={<AccountCircle />}
                                label="James Clear"
                                variant="outlined"
                                sx={{ color: "grey.400", width: "fit-content", fontSize: "small", m: 0, p: 0 }}
                            />
                        </Typography>
                        <Typography variant="caption" sx={{ color: "grey.400" }}>
                            1.93M followers
                            <Box component="span" sx={{ mx: 1 }}>
                                •
                            </Box>
                            720 readers
                        </Typography>

                        <Box sx={{ pt: 1, display: "flex", gap: 1, "& > *": { fontSize: "small", } }}>
                            <Chip variant="outlined" label="Follow" icon={<NotificationsIcon />} size="small" sx={{ fontSize: "small", p: 1, py: 1.7 }} />
                            <Chip variant="outlined" label="Ask" icon={<NotificationsIcon />} size="small" sx={{ fontSize: "small", p: 1, py: 1.7 }} />
                        </Box>
                    </Box>
                </Box>
                {/* Navigation Tabs */}
                <Box sx={{ borderTop: 1, borderColor: "divider", ml: 3, px: 1, mt: 5, width: "fit-content", borderRadius: 0 }}>
                    <Tabs value={value} onChange={handleChange} aria-label="main feed tabs" sx={{ mt: 0 }}>
                        {["Chapters", "Questions", "Author", "About"].map((label, index) => (
                            <Tab key={index} label={<Chip label={label} variant="outlined" />} sx={{ textTransform: 'none', fontWeight: 500 }} />
                        ))}
                    </Tabs>
                </Box>
            </Container>

            {/* Container for content*/}
            <Container
                maxWidth={false}
                disableGutters
                sx={{
                    position: "sticky",
                    top: 0,
                    height: "100vh",
                    width: "90%",
                    overflow: "hidden",
                    zIndex: 10,
                    bgcolor: "background.default",
                    m: "auto",
                    py: 2,
                }}
            >
                <Grid container columns={{ xs: 4, sm: 8, md: 12 }} sx={{ height: "100%", gap: 0.5 }}>
                    {/* Left Column (not scrollable) */}
                    <Grid
                        size={{ xs: 4, sm: 8, md: 3 }}
                        sx={{
                            height: "fit-content",
                            maxHeight: "100%",
                            overflow: "hidden",
                            overflowY: "auto",
                            scrollbarWidth: "none", // Firefox
                            '&::-webkit-scrollbar': { display: 'none' }, // Chrome, Safari
                        }}
                    >
                        <Paper variant="elevation" elevation={0} sx={{
                            p: 2,
                            mb: 2,
                            border: "1px solid rgba(33, 19, 116, 0.3)",
                            borderRadius: 2
                        }}>
                            <h2 style={{ marginTop: 0, marginBottom: 2 }}>Intro</h2>
                            <Typography
                                component="div"
                                sx={{
                                    whiteSpace: "pre-wrap",
                                    wordBreak: "break-word",
                                    lineHeight: 1.6,
                                    width: "100%",
                                    overflowY: "hidden",
                                }}
                            >
                                {`In 2012, James Clear began publishing articles on habits and human behavior. Over the years, his writing reached millions, leading to speaking opportunities with Fortune 500 companies, NFL teams, and universities. Despite this success, he did not start out as an expert.

His story began with a severe injury in high school—a baseball bat to the face that left him in a medically induced coma. Recovery was long and slow. Upon returning to school, he was not the strongest, fastest, or most skilled. But he started small. Each day was a slow build: physical rehab, academic recovery, and the gradual formation of better routines.

Eventually, small habits stacked up. He made it to the college baseball team, earned academic honors, and won awards. It was not the result of a single transformation, but of hundreds of small improvements.

This book is about those small changes. Tiny routines, performed consistently, lead to significant life shifts. These are "atomic habits"—small and powerful.

The central idea: real change comes from the compound effect of hundreds of small decisions—doing two push-ups a day, waking up five minutes earlier, or holding a single short phone call. Too often, people convince themselves that massive success requires massive action, but small habits, repeated over time, are what shape lives.`}
                            </Typography>
                        </Paper>

                        <TableOfContents />
                    </Grid>

                    {/* Middle Column (scrollable) */}
                    <Grid
                        size={{ xs: 4, sm: 8, md: 5.5 }}
                        sx={{
                            height: "100%",
                            overflowY: "auto",
                            p: 0,
                            scrollbarWidth: "none", // Firefox
                            '&::-webkit-scrollbar': { display: 'none' }, // Chrome, Safari
                        }}
                    >
                        <MainContent />
                    </Grid>

                    {/* Right Column (not scrollable) */}
                    <Grid
                        size={{ xs: 4, sm: 8, md: "grow" }}
                        sx={{
                            height: "100%",
                            overflow: "hidden",
                            p: 0,
                            borderRadius: 3,
                            bgcolor: "background.paper",
                            border: "1px solid rgba(33, 19, 116, 0.3)",
                        }}
                    >
                        <Box sx={{ height: "100%" }} />
                    </Grid>
                </Grid>
            </Container>
        </Container >
    )
}
