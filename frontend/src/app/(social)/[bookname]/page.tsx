"use client"

import * as React from "react"
import Image from "next/image"
import Link from "next/link"
import MenuItem from "@mui/material/MenuItem";
import Menu from "@mui/material/Menu";
import IconButton from "@mui/material/IconButton";
import Chip from "@mui/material/Chip";
import Paper from "@mui/material/Paper";
import Box from "@mui/material/Box";
import Tabs from "@mui/material/Tabs";
import Tab from "@mui/material/Tab";
import Button from "@mui/material/Button";
import Typography from "@mui/material/Typography";
import CheckCircleIcon from "@mui/icons-material/CheckCircle"
import NotificationsIcon from "@mui/icons-material/Notifications"
import KeyboardArrowDownIcon from "@mui/icons-material/KeyboardArrowDown"
import SearchIcon from "@mui/icons-material/Search"
import Container from '@mui/material/Container';
import Avatar from '@mui/material/Avatar';
import AccountCircle from '@mui/icons-material/AccountCircle';
import Grid from "@mui/material/Grid";
import TableOfContents from "@components/social/TableOfContent";
import MainContent from "@components/social/Chapter";
import Divider from '@mui/material/Divider';

export default function BookPage() {
    const [value, setValue] = React.useState(0);

    const handleChange = (event: React.SyntheticEvent, newValue: number) => {
        setValue(newValue)
    }

    const small = (v: string) => (<Typography variant="caption"> {v} </Typography>)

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

                        <Typography variant="caption" sx={{ color: "grey.400", mb: 0.7 }}> Philosophy </Typography>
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
                                {`All the world is changing around technology and you may contribute a line of code. What will yours be?

Subscribe for startup advice, founder stories, and a look inside Y Combinator.`}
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
