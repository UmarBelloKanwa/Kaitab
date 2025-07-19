"use client";

import {
    AppBar,
    Toolbar,
    Typography,
    Button,
    TextField,
    InputAdornment,
    Box,
    Avatar,
    useMediaQuery,
    useTheme,
    IconButton,
    Chip
} from "@mui/material"
import {
    Search,
    Menu as MenuIcon,
    AccountCircle
} from "@mui/icons-material";
import AddIcon from "@mui/icons-material/Add";
import { useState } from "react"


export default function Header() {
    const muiTheme = useTheme()
    const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false)
    const isMobile = useMediaQuery(muiTheme.breakpoints.down("md"))

    const handleDrawerToggle = () => {
        setMobileDrawerOpen(!mobileDrawerOpen)
    }

    return (
        <AppBar position="static" variant="outlined" sx={{ borderRight: "none", backgroundColor: "background.paper" }}>
            <Toolbar sx={{ justifyContent: "space-between", px: { xs: 2, sm: 3 } }}>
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

                <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                    <Chip label="Create" icon={<AddIcon />} component={Button} sx={{
                        borderRadius: 1,
                    }} />
                    <AccountCircle fontSize="large" />
                </Box>
            </Toolbar>
        </AppBar>
    )
}