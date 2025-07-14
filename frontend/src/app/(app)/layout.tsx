"use client"
import {
    Typography,
    Box,
    IconButton,
    Divider,
    Drawer,
    List,
    ListItem,
    ListItemButton,
    ListItemIcon,
    useMediaQuery,
    useTheme,
} from "@mui/material"
import {
    Search,
    Apps,
    Add,
    Close,
    Bookmark,
} from "@mui/icons-material"
import React, { useState } from "react"


const sidebarItems = [
    {
        icon: <Box
            component="img"
            src="/assets/images/logo.png"
            sx={() => ({
                width: "20px",
                height: "20px",
                m: 'auto',
                mt: 0,
                mb: 0,
            })}
        />, active: true, label: "Home"
    },
    { icon: <Bookmark />, label: "Bookmar" },
    { icon: <Apps />, label: "Discover" },
    { icon: <Search />, label: "Search" },
    { icon: <Add />, label: "Write" },
]

export default function AppLayout({ children }: { children: React.ReactNode }) {
    const muiTheme = useTheme()
    const isMobile = useMediaQuery(muiTheme.breakpoints.down("md"))
    const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false)

    const handleDrawerToggle = () => {
        setMobileDrawerOpen(!mobileDrawerOpen)
    }

    const sidebarContent = (
        <List sx={{ p: 1, mt: 2 }}>
            {sidebarItems.map((item, index) => (
                <ListItem key={index} disablePadding sx={{ mb: 2 }}>
                    <ListItemButton
                        sx={{
                            minHeight: 48,
                            justifyContent: "center",
                            px: 2,
                            borderRadius: "8px",
                            color: item.active ? "white" : "#b0b0b0",
                            "&:hover": {
                                bgcolor: item.active ? "rgba(25, 125, 255, 0.3)" : "#333",
                            },
                        }}
                        onClick={() => isMobile && setMobileDrawerOpen(false)}
                    >
                        <ListItemIcon
                            sx={{
                                minWidth: 0,
                                justifyContent: "center",
                                color: "inherit",
                            }}
                        >
                            {item.icon}
                        </ListItemIcon>
                    </ListItemButton>
                </ListItem>
            ))}
        </List>
    )

    return (
        <Box sx={{ display: "flex", minHeight: "100vh", }}>
            {/* Desktop Sidebar */}
            {!isMobile && (
                <Drawer
                    variant="permanent"
                    sx={{
                        width: 60,
                        flexShrink: 0,
                        "& .MuiDrawer-paper": {
                            width: 60,
                            boxSizing: "border-box",
                            borderRight: "1px solid divider",
                            top: 0,
                            height: "100vh",
                        },
                    }}
                >
                    {sidebarContent}
                </Drawer>
            )}

            {/* Mobile Sidebar */}
            {isMobile && (
                <Drawer
                    variant="temporary"
                    open={mobileDrawerOpen}
                    onClose={handleDrawerToggle}
                    ModalProps={{
                        keepMounted: true,
                    }}
                    sx={{
                        "& .MuiDrawer-paper": {
                            width: 240,
                            boxSizing: "border-box",
                            borderRight: "1px solid #333",
                        },
                    }}
                >
                    <Box sx={{ p: 2, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <Typography variant="h6" sx={{ fontWeight: 600, color: "white" }}>
                            Navigation
                        </Typography>
                        <IconButton onClick={handleDrawerToggle} sx={{ color: "white" }}>
                            <Close />
                        </IconButton>
                    </Box>
                    <Divider />
                    {sidebarContent}
                </Drawer>
            )}
            <Box sx={{ flexGrow: 1, ml: isMobile ? 0 : "auto" }}>
                {children}
            </Box>
        </Box>
    )
}