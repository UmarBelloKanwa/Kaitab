"use client";

import {
    Box,
    useMediaQuery,
    useTheme,
} from "@mui/material";
import React from "react";
import Sidebar from "@components/social/Sidebar";
import Header from "@components/social/Header"

export default function AppLayout({ children }: { children: React.ReactNode }) {
    const muiTheme = useTheme()
    const isMobile = useMediaQuery(muiTheme.breakpoints.down("md"))

    return (
        <Box sx={{ display: "flex", minHeight: "100vh", }}>
            <Sidebar />
            <Box sx={{ flexGrow: 1, ml: isMobile ? 0 : "auto", }}>
                <Header />
                {children}
            </Box>
        </Box>
    )
}