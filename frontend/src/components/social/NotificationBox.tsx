import React from "react";
import {
    Popover,
    List,
    ListItem,
    ListItemText,
    ListItemAvatar,
    Typography,
    Divider,
    Button,
    Box,
    Avatar
} from "@mui/material";

import { useRouter } from "next/navigation";

interface Notification {
    id: number;
    title: string;
    message: string;
    time: string;
    read: boolean;
    avatar: string;
}

interface Props {
    notifications: Notification[];
    unreadCount: number;
    notificationAnchor: HTMLDivElement | null;
    handleNotificationClose: () => void;
    markAsRead: (id: number) => void;
    markAllAsRead: () => void;
}

export default function NotificationBox({
    notifications,
    unreadCount,
    notificationAnchor,
    handleNotificationClose,
    markAsRead,
    markAllAsRead
}: Props) {
    const router = useRouter();
    const isNotificationOpen = Boolean(notificationAnchor);
    const [hoverOverBox, setHoverOverBox] = React.useState(false);
    const [scrolling, setScrolling] = React.useState(false);
    const scrollTimeout = React.useRef<NodeJS.Timeout | null>(null);

    const handleScroll = () => {
        setScrolling(true);
        if (scrollTimeout.current) clearTimeout(scrollTimeout.current);
        scrollTimeout.current = setTimeout(() => setScrolling(false), 800); // hide after 0.8s
    };
    return (
        <Popover
            open={isNotificationOpen}
            anchorEl={notificationAnchor}
            onClose={handleNotificationClose}
            anchorOrigin={{ vertical: "bottom", horizontal: "right" }}
            transformOrigin={{ vertical: "top", horizontal: "right" }}
            PaperProps={{
                sx: {
                    width: 350,
                    maxHeight: 700,
                    mt: 1,
                    boxShadow: 4,
                    borderRadius: 1,
                }
            }}
            disableScrollLock
        >
            <Box sx={{ p: 2, borderBottom: 1, borderColor: "divider" }}>
                <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <Typography variant="h6">Notifications</Typography>
                    {unreadCount > 0 && (
                        <Button size="small" onClick={markAllAsRead}>
                            Mark all as read
                        </Button>
                    )}
                </Box>
            </Box>

            <List
                sx={{
                    p: 0, maxHeight: 470,
                    overflowY: hoverOverBox ? "auto" : "hidden",
                    scrollbarWidth: "thin", // Firefox
                    "&::-webkit-scrollbar": {
                        width: scrolling ? "6px" : "0px", // Chrome/Edge/Safari
                        transition: "width 0.3s ease"
                    },
                    "&::-webkit-scrollbar-thumb": {
                        backgroundColor: "rgba(0,0,0,0.3)",
                        borderRadius: "3px"
                    }
                }}
                onMouseEnter={() => setHoverOverBox(true)}
                onMouseLeave={() => {
                    setHoverOverBox(false);
                    setScrolling(false);
                }}
                onScroll={handleScroll}
            >
                {notifications.map((notification, index) => (
                    <Box key={notification.id}>
                        <ListItem
                            sx={{
                                backgroundColor: notification.read ? "transparent" : "action.hover",
                                cursor: "pointer",
                                "&:hover": { backgroundColor: "action.selected" },
                            }}
                            onClick={() => markAsRead(notification.id)}
                        >
                            <ListItemAvatar>
                                <Avatar src={notification.avatar} />
                            </ListItemAvatar>
                            <ListItemText

                                primary={notification.title}
                                secondary={
                                    <>
                                        <Typography component="span" variant="body2" color="text.secondary" display="block">
                                            {notification.message}
                                        </Typography>
                                        <Typography component="span" variant="caption" color="text.secondary" display="block">
                                            {notification.time}
                                        </Typography>
                                    </>
                                }
                            />
                            {!notification.read && (
                                <Box
                                    sx={{
                                        width: 8,
                                        height: 8,
                                        borderRadius: "50%",
                                        backgroundColor: "primary.main",
                                        ml: 1,
                                    }}
                                />
                            )}
                        </ListItem>
                        {index < notifications.length - 1 && <Divider />}
                    </Box>
                ))}
                <Box sx={{ m: 1, textAlign: "center" }}>
                    <Button
                        color="secondary"
                        fullWidth
                        onClick={() => {
                            handleNotificationClose();
                            router.push("/notifications");
                        }}
                    >
                        View All Notifications
                    </Button>
                </Box>
            </List>
        </Popover >
    );
}
