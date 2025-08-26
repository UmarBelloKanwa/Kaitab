"use client";

import {
    AppBar,
    Toolbar,
    Button,
    TextField,
    InputAdornment,
    Box,
    useMediaQuery,
    useTheme,
    IconButton,
    Tooltip,
    Chip
} from "@mui/material";
import NotificationsIcon from '@mui/icons-material/Notifications';
import Badge from '@mui/material/Badge';
import Avatar from "@mui/material/Avatar";

import {
    Search,
    Menu as MenuIcon,
    AccountCircle
} from "@mui/icons-material";
import AddIcon from "@mui/icons-material/Add";
import React, { useState, useRef } from "react";
import { useRouter } from "next/navigation";
import NotificationBox from "@/components/social/NotificationBox";
import useNotifications from "@/hooks/social/useNotifications";

export default function Header() {
    const router = useRouter();
    const muiTheme = useTheme();
    const isMobile = useMediaQuery(muiTheme.breakpoints.down("md"));


    // ✅ Get notifications from hook
    const {
        unreadCount,
    } = useNotifications();

    const [notificationAnchor, setNotificationAnchor] = useState<HTMLDivElement | null>(null);
    const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false);
    const boxRef = useRef<HTMLDivElement | null>(null);

    const handleNotificationClose = () => {
        setNotificationAnchor(null);
    };

    const handleNotificationClick = () => {
        if (isMobile) {
            router.push("/notifications");
        } else {
            setNotificationAnchor(boxRef.current);
        }
    };

    const handleDrawerToggle = () => {
        setMobileDrawerOpen(!mobileDrawerOpen);
    };

    return (
        <AppBar
            position="static"
            variant="outlined"
            sx={{ borderRight: "none", backgroundColor: "background.paper" }}
        >
            <Toolbar sx={{ justifyContent: "space-between", px: { xs: 3, sm: 3 } }}>
                <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                    {isMobile && (
                        <IconButton onClick={handleDrawerToggle} sx={{ color: "white" }}>
                            <MenuIcon />
                        </IconButton>
                    )}
                    {!isMobile && (
                        <Box
                            component="img"
                            src="/assets/images/name.png"
                            sx={{
                                width: { xs: '100px', sm: "110px", md: "95px" },
                                height: { xs: '25px', sm: '30px', md: '27px' },
                                m: 'auto',
                                mt: 0,
                                mb: 0
                            }}
                        />
                    )}
                </Box>

                {/* Search */}
                <TextField
                    placeholder="Search Robooks or Authors"
                    size="small"
                    sx={{
                        width: { xs: "60%", sm: "400px", md: "500px" },
                        "& .MuiOutlinedInput-root": {
                            color: "white",
                            "& fieldset": {
                                backgroundColor: "rgba(93, 99, 190, 0.1)",
                                border: `1px solid rgba(14, 14, 105, 0.3)`,
                            },
                            "&:hover fieldset": { borderColor: "#777" },
                            "&.Mui-focused fieldset": {
                                backgroundColor: "rgba(93, 99, 190, 0.1)",
                                border: `1px solid rgba(14, 14, 105, 0.3)`,
                            },
                        },
                        "& .MuiInputBase-input::placeholder": { color: "#b0b0b0" },
                    }}
                    InputProps={{
                        startAdornment: (
                            <InputAdornment position="start">
                                <Search sx={{ color: "#b0b0b0" }} />
                            </InputAdornment>
                        ),
                    }}
                />

                <Box ref={boxRef} sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                    <Tooltip title="Upload book">
                        <Chip
                            label="Create"
                            icon={<AddIcon />}
                            component={Button}
                            sx={{ borderRadius: 1 }}
                            onClick={() => { router.push("/publish") }}
                        />
                    </Tooltip>

                    <Badge badgeContent={unreadCount} color="error">
                        <Avatar
                            sx={{
                                backgroundColor: "rgba(255,255,255,0.2)",
                                backdropFilter: "blur(10px)",
                            }}
                        >
                            <IconButton
                                size="large"
                                aria-label="show notifications"
                                onClick={handleNotificationClick}
                                sx={{ color: "white" }}
                            >
                                <NotificationsIcon />
                            </IconButton>
                        </Avatar>
                    </Badge>
                    <AccountCircle fontSize="large" />
                </Box>
            </Toolbar>

            <NotificationBox
                notificationAnchor={notificationAnchor}
                handleNotificationClose={handleNotificationClose}
            />
        </AppBar>
    );
}
