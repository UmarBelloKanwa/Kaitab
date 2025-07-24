"use client"

import * as React from "react"
import Image from "next/image"
import Link from "next/link"
import { Box, Typography, Button, Tabs, Tab, Menu, MenuItem, IconButton, Chip } from "@mui/material" // Added Container import
import CheckCircleIcon from "@mui/icons-material/CheckCircle"
import NotificationsIcon from "@mui/icons-material/Notifications"
import KeyboardArrowDownIcon from "@mui/icons-material/KeyboardArrowDown"
import SearchIcon from "@mui/icons-material/Search"
import Container from '@mui/material/Container';
import Avatar from '@mui/material/Avatar';
import AccountCircle from '@mui/icons-material/AccountCircle';

export default function Book() {
    const [anchorEl, setAnchorEl] = React.useState<null | HTMLElement>(null)
    const open = Boolean(anchorEl)

    const handleClick = (event: React.MouseEvent<HTMLButtonElement>) => {
        setAnchorEl(event.currentTarget)
    }

    const handleClose = () => {
        setAnchorEl(null)
    }

    // State for active tab, defaulting to 'playlists'
    const [value, setValue] = React.useState("playlists")

    const handleChange = (event: React.SyntheticEvent, newValue: string) => {
        setValue(newValue)
    }

    return (
        <Container sx={{ mt: 1 }}>
            <Box sx={{ minHeight: "100vh", bgcolor: "grey.950", color: "white" }}>
                {/* Banner Image */}
                <Box sx={{ bgcolor: "background.paper", width: "100%", height: { xs: 200, md: 250, }, overflow: "hidden", border: "1px solid rgba(33, 19, 116, 0.3)", mt: 1, borderRadius: 2 }}>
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
                        gap: { xs: 2, md: 5 },
                        width: "95%",
                        m: "auto"
                    }}
                >
                    <Box
                        sx={{
                            width: { xs: 96, md: 170 },
                            height: { xs: 96, md: 170 },
                            mt: -3.7,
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
                    <Box sx={{ flex: 1, display: "flex", flexDirection: "column", gap: 0.5 }}>
                        <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                            <Typography
                                variant="h4"
                                component="h1"
                                sx={{ fontWeight: "bold", fontSize: { xs: "1.5rem", md: "2rem", lg: "2.25rem" } }}
                            >
                                Atomic Habits
                            </Typography>
                        </Box>
                        <Chip
                            avatar={<AccountCircle />}
                            label="Avatar"
                            sx={{ width: "fit-content", py: 0, }}

                        />
                        <Typography variant="body2" sx={{ color: "grey.400" }}>
                            1.93M followers
                            <Box component="span" sx={{ mx: 1 }}>
                                •
                            </Box>
                            720 readers
                        </Typography>

                        <Box sx={{ pt: 1, display: "flex", gap: 1 }}>
                            <Chip label="Follow" icon={<NotificationsIcon />} />
                            <Chip label="Ask" icon={<NotificationsIcon />} />
                        </Box>
                    </Box>
                </Box>

                {/* Navigation Tabs */}
                <Box sx={{ borderBottom: 1, borderColor: "grey.700" }}>
                    <Container sx={{ px: { xs: 2, sm: 3, md: 4 } }}>
                        <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                            <Tabs
                                value={value}
                                onChange={handleChange}
                                aria-label="channel navigation tabs"
                                variant="scrollable"
                                scrollButtons="auto"
                                allowScrollButtonsMobile
                                sx={{
                                    "& .MuiTabs-indicator": {
                                        backgroundColor: "white",
                                    },
                                    "& .MuiTab-root": {
                                        color: "grey.300",
                                        textTransform: "none",
                                        minWidth: "auto",
                                        px: { xs: 1.5, md: 2 },
                                        py: 1.5,
                                        "&:hover": {
                                            color: "white",
                                        },
                                    },
                                    "& .Mui-selected": {
                                        color: "white !important",
                                        fontWeight: "medium",
                                    },
                                }}
                            >
                                <Tab label="Home" value="home" component={Link} href="#" />
                                <Tab label="Videos" value="videos" component={Link} href="#" />
                                <Tab label="Shorts" value="shorts" component={Link} href="#" />
                                <Tab label="Live" value="live" component={Link} href="#" />
                                <Tab label="Podcasts" value="podcasts" component={Link} href="#" />
                                <Tab label="Playlists" value="playlists" component={Link} href="#" />
                                <Tab label="Posts" value="posts" component={Link} href="#" />
                            </Tabs>
                            <IconButton sx={{ color: "grey.300", "&:hover": { color: "white" } }}>
                                <SearchIcon />
                                <Box component="span" sx={{ srOnly: true }}>
                                    Search
                                </Box>
                            </IconButton>
                        </Box>
                    </Container>
                </Box>

                {/* Placeholder for content below tabs */}
                <Container sx={{ px: { xs: 2, sm: 3, md: 4 }, py: 4 }}>
                    <Typography variant="h6" sx={{ fontWeight: "semibold", color: "grey.300" }}>
                        Channel Content Goes Here
                    </Typography>
                    <Typography variant="body1" sx={{ color: "grey.400", mt: 1 }}>
                        This area would display videos, playlists, or other channel content.
                    </Typography>
                </Container>
            </Box>
        </Container>
    )
}
