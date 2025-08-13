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
    Chip
} from "@mui/material"
import NotificationsIcon from '@mui/icons-material/Notifications';
import Badge from '@mui/material/Badge';
import Avatar from "@mui/material/Avatar";

import {
    Search,
    Menu as MenuIcon,
    AccountCircle
} from "@mui/icons-material";
import AddIcon from "@mui/icons-material/Add";
import React, { useState } from "react";
import { useRouter } from "next/navigation";
import NotificationBox from "@/components/social/NotificationBox";


const mockNotifications = [
    {
        id: 1,
        title: "New message from John",
        message: "Hey, how are you doing?",
        time: "2 minutes ago",
        read: false,
        avatar: "/api/placeholder/40/40",
    },
    {
        id: 2,
        title: "Your post was liked",
        message: "Sarah liked your recent post",
        time: "1 hour ago",
        read: false,
        avatar: "/api/placeholder/40/40",
    },
    {
        id: 3,
        title: "Event reminder",
        message: "Team meeting starts in 30 minutes",
        time: "3 hours ago",
        read: true,
        avatar: "/api/placeholder/40/40",
    },
    {
        id: 4,
        title: "New follower",
        message: "Mike started following you",
        time: "1 day ago",
        read: true,
        avatar: "/api/placeholder/40/40",
    },
    {
        id: 5,
        title: "New follower",
        message: "Mike started following you",
        time: "1 day ago",
        read: true,
        avatar: "/api/placeholder/40/40",
    },
    {
        id: 6,
        title: "New follower",
        message: "Mike started following you",
        time: "1 day ago",
        read: true,
        avatar: "/api/placeholder/40/40",
    },
    {
        id: 7,
        title: "New follower",
        message: "Mike started following you",
        time: "1 day ago",
        read: true,
        avatar: "/api/placeholder/40/40",
    },

    {
        id: 8,
        title: "New follower",
        message: "Mike started following you",
        time: "1 day ago",
        read: true,
        avatar: "/api/placeholder/40/40",
    },
    {
        id: 9,
        title: "New follower",
        message: "Mike started following you",
        time: "1 day ago",
        read: true,
        avatar: "/api/placeholder/40/40",
    },
]


export default function Header() {
    const [notificationAnchor, setNotificationAnchor] = useState<HTMLDivElement | null>(null)

    const [notifications, setNotifications] = useState(mockNotifications)
    const router = useRouter();
    const unreadCount = notifications.filter((n) => !n.read).length
    const boxRef = React.useRef<HTMLDivElement | null>(null);
    const handleNotificationClose = () => {
        setNotificationAnchor(null);
    };

    const markAsRead = (id: number) => {
        setNotifications((prev) =>
            prev.map((n) => (n.id === id ? { ...n, read: true } : n))
        );
    };

    const markAllAsRead = () => {
        setNotifications((prev) => prev.map((n) => ({ ...n, read: true })));
    };
    const handleNotificationClick = (event: React.MouseEvent<HTMLButtonElement>) => {
        if (isMobile) {
            // Navigate to notifications page on mobile
            router.push("/notifications")
        } else {
            // Show popover on desktop
            setNotificationAnchor(boxRef.current)
        }
    }
    const muiTheme = useTheme()
    const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false)
    const isMobile = useMediaQuery(muiTheme.breakpoints.down("md"))

    const handleDrawerToggle = () => {
        setMobileDrawerOpen(!mobileDrawerOpen)
    }

    return (
        <AppBar position="static" variant="outlined" sx={{ borderRight: "none", backgroundColor: "background.paper" }}>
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
                            sx={() => ({
                                width: { xs: '100px', sm: "110px", md: "95px" },
                                height: { xs: '25px', sm: '30px', md: '27px' },
                                m: 'auto',
                                mt: { xs: 0, sm: 0, md: 0, },
                                mb: 0
                            })}
                        />
                    )}
                </Box>

                {/* Centered Search */}
                <TextField
                    placeholder="Search Kaitab"
                    size="small"
                    sx={{
                        width: { xs: "60%", sm: "400px", md: "500px" },
                        "& .MuiOutlinedInput-root": {
                            color: "white",
                            "& fieldset": {
                                backgroundColor: "rgba(93, 99, 190, 0.1)",
                                border: `1px solid rgba(14, 14, 105, 0.3)`,
                            },
                            "&:hover fieldset": {
                                borderColor: "#777",
                            },
                            "&.Mui-focused fieldset": {
                                backgroundColor: "rgba(93, 99, 190, 0.1)",
                                border: `1px solid rgba(14, 14, 105, 0.3)`,
                            },
                        },
                        "& .MuiInputBase-input::placeholder": {
                            color: "#b0b0b0",
                        },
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
                    <Chip label="Create" icon={<AddIcon />} component={Button} sx={{
                        borderRadius: 1,
                    }} />
                    <Badge badgeContent={unreadCount} color="error">
                        <Avatar
                            sx={{
                                backgroundColor: "rgba(255,255,255,0.2)",
                                backdropFilter: "blur(10px)",
                            }}
                        >
                            <IconButton
                                size="large"
                                aria-label="show 17 new notifications"
                                onClick={handleNotificationClick} sx={{ color: "white" }}
                            >
                                <NotificationsIcon />
                            </IconButton>
                        </Avatar>
                    </Badge>
                    <AccountCircle fontSize="large" />
                </Box>
            </Toolbar>
            <NotificationBox
                notifications={notifications}
                unreadCount={unreadCount}
                notificationAnchor={notificationAnchor}
                handleNotificationClose={handleNotificationClose}
                markAsRead={markAsRead}
                markAllAsRead={markAllAsRead}
            />
        </AppBar>
    )
}