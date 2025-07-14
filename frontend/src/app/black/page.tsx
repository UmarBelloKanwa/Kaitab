"use client"
import {
    AppBar,
    Toolbar,
    Typography,
    Button,
    TextField,
    InputAdornment,
    Box,
    Container,
    Card,
    CardContent,
    Avatar,
    IconButton,
    Chip,
    Paper,
    Divider,
    Drawer,
    List,
    ListItem,
    ListItemButton,
    ListItemIcon,
    useMediaQuery,
    useTheme,
    CardMedia,
} from "@mui/material"
import {
    Search,
    FavoriteOutlined,
    ChatBubbleOutline,
    ShareOutlined,
    MoreHoriz,
    Home,
    Apps,
    Chat,
    Notifications,
    Add,
    Menu as MenuIcon,
    Close,
    Bookmark,
    ChevronLeft,
    ChevronRight,
} from "@mui/icons-material"
import { ThemeProvider, createTheme } from "@mui/material/styles"
import { useState } from "react"

const darkTheme = createTheme({
    palette: {
        mode: "dark",
        primary: {
            main: "#FF6719",
        },
        background: {
            default: "#1a1a1a",
            paper: "#2a2a2a",
        },
        text: {
            primary: "#ffffff",
            secondary: "#b0b0b0",
        },
    },
    typography: {
        fontFamily: '"Inter", "Helvetica", "Arial", sans-serif',
    },
    components: {
        MuiAppBar: {
            styleOverrides: {
                root: {
                    backgroundColor: "#1a1a1a",
                    borderBottom: "1px solid #333",
                },
            },
        },
        MuiCard: {
            styleOverrides: {
                root: {
                    backgroundColor: "#2a2a2a",
                    border: "1px solid #333",
                },
            },
        },
    },
})

const categories = [
    "Home",
    "Following",
    "New Bestsellers",
    "Culture",
    "Technology",
    "Business",
    "U.S. Politics",
    "Finance",
    "Food & Drink",
    "Sports",
    "Art & Illustration",
    "World Politics",
    "Health",
]

const featuredPosts = [
    {
        id: 1,
        newsletter: "Glasp Newsletter",
        title: "How to Find Your Hidden Creative...",
        readTime: "3m read",
        image: "/placeholder.svg?height=120&width=200",
        hasCloseButton: true,
    },
    {
        id: 2,
        newsletter: "30mg Stress Challenge",
        title: "Leadership by 16... Managing Stress Challenge Recap",
        readTime: "3m read",
        image: "/placeholder.svg?height=120&width=200",
        hasCloseButton: true,
    },
    {
        id: 3,
        newsletter: "Glasp Newsletter",
        title: "The Only 2-Minute Daily Habit That's...",
        readTime: "5m read",
        image: "/placeholder.svg?height=120&width=200",
        hasCloseButton: true,
    },
    {
        id: 4,
        newsletter: "Mindset Audit",
        title: "Are Mental Models Quietly Shaping You...",
        readTime: "4m read",
        image: "/placeholder.svg?height=120&width=200",
        badge: "DAY 1",
        hasCloseButton: true,
    },
]

const sidebarItems = [
    { icon: <Home />, active: true, label: "Home" },
    { icon: <Apps />, label: "Discover" },
    { icon: <Chat />, label: "Inbox" },
    { icon: <Notifications />, label: "Notifications" },
    { icon: <Search />, label: "Search" },
    { icon: <Add />, label: "Write" },
]

export default function SubstackHomepage() {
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
                            bgcolor: item.active ? "#FF6719" : "transparent",
                            color: item.active ? "white" : "#b0b0b0",
                            "&:hover": {
                                bgcolor: item.active ? "#FF6719" : "#333",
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
        <ThemeProvider theme={darkTheme}>
            <Box sx={{ display: "flex", minHeight: "100vh", bgcolor: "#1a1a1a" }}>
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
                                bgcolor: "#1a1a1a",
                                borderRight: "1px solid #333",
                                top: 0,
                                height: "100vh",
                            },
                        }}
                    >
                        {/* Orange bookmark icon at top */}
                        <Box sx={{ p: 1, mt: 1 }}>
                            <IconButton
                                sx={{
                                    width: 40,
                                    height: 40,
                                    bgcolor: "#FF6719",
                                    color: "white",
                                    "&:hover": { bgcolor: "#e55a15" },
                                }}
                            >
                                <Bookmark />
                            </IconButton>
                        </Box>
                        {sidebarContent}

                        {/* Bottom icons */}
                        <Box sx={{ mt: "auto", p: 1, mb: 2 }}>
                            <IconButton
                                sx={{
                                    width: 40,
                                    height: 40,
                                    bgcolor: "#FFD700",
                                    color: "black",
                                    mb: 1,
                                    "&:hover": { bgcolor: "#FFC700" },
                                }}
                            >
                                <Typography sx={{ fontSize: "12px", fontWeight: "bold" }}>🌙</Typography>
                            </IconButton>
                        </Box>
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
                                bgcolor: "#1a1a1a",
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
                        <Divider sx={{ borderColor: "#333" }} />
                        {sidebarContent}
                    </Drawer>
                )}

                {/* Main Content */}
                <Box sx={{ flexGrow: 1, ml: isMobile ? 0 : "60px" }}>
                    {/* Header */}
                    <AppBar position="static" elevation={0}>
                        <Toolbar sx={{ justifyContent: "space-between", px: { xs: 2, sm: 3 } }}>
                            <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                                {isMobile && (
                                    <IconButton onClick={handleDrawerToggle} sx={{ color: "white" }}>
                                        <MenuIcon />
                                    </IconButton>
                                )}
                                {!isMobile && (
                                    <Typography variant="h5" sx={{ color: "white", fontWeight: 600 }}>
                                        Home
                                    </Typography>
                                )}
                            </Box>

                            {/* Centered Search */}
                            <TextField
                                placeholder="Search Substack"
                                size="small"
                                sx={{
                                    width: { xs: "60%", sm: "400px", md: "500px" },
                                    "& .MuiOutlinedInput-root": {
                                        bgcolor: "#333",
                                        borderRadius: "20px",
                                        color: "white",
                                        "& fieldset": {
                                            borderColor: "#555",
                                        },
                                        "&:hover fieldset": {
                                            borderColor: "#777",
                                        },
                                        "&.Mui-focused fieldset": {
                                            borderColor: "#FF6719",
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
                                <Button
                                    sx={{
                                        color: "white",
                                        textTransform: "none",
                                        display: { xs: "none", sm: "block" },
                                    }}
                                >
                                    Dashboard
                                </Button>
                                <Avatar
                                    sx={{
                                        width: 32,
                                        height: 32,
                                        bgcolor: "#FFD700",
                                        color: "black",
                                        fontSize: "14px",
                                    }}
                                >
                                    🌙
                                </Avatar>
                            </Box>
                        </Toolbar>
                    </AppBar>

                    {/* Navigation Categories */}
                    <Box sx={{ bgcolor: "#1a1a1a", borderBottom: "1px solid #333", px: { xs: 2, sm: 3 } }}>
                        <Box
                            sx={{
                                display: "flex",
                                gap: { xs: 2, sm: 3 },
                                py: 2,
                                overflowX: "auto",
                                "&::-webkit-scrollbar": { display: "none" },
                            }}
                        >
                            {categories.map((category, index) => (
                                <Button
                                    key={category}
                                    sx={{
                                        color: index === 0 ? "white" : "#b0b0b0",
                                        textTransform: "none",
                                        borderBottom: index === 0 ? "2px solid #FF6719" : "none",
                                        borderRadius: 0,
                                        pb: 1,
                                        flexShrink: 0,
                                        "&:hover": {
                                            bgcolor: "transparent",
                                            color: "white",
                                        },
                                    }}
                                >
                                    {category}
                                </Button>
                            ))}
                        </Box>
                    </Box>

                    <Container maxWidth="lg" sx={{ py: 3, px: { xs: 2, sm: 3 } }}>
                        {/* Featured Posts Carousel */}
                        <Box sx={{ mb: 4, position: "relative" }}>
                            <Box
                                sx={{
                                    display: "flex",
                                    gap: 2,
                                    overflowX: "auto",
                                    pb: 2,
                                    "&::-webkit-scrollbar": { display: "none" },
                                }}
                            >
                                {featuredPosts.map((post) => (
                                    <Card
                                        key={post.id}
                                        sx={{
                                            minWidth: 280,
                                            height: 160,
                                            position: "relative",
                                            cursor: "pointer",
                                            flexShrink: 0,
                                            bgcolor: "#2a2a2a",
                                            "&:hover": {
                                                transform: "translateY(-2px)",
                                                transition: "transform 0.2s",
                                            },
                                        }}
                                    >
                                        <Box sx={{ position: "relative", height: "100%" }}>
                                            <CardMedia
                                                component="img"
                                                height="100"
                                                image={post.image}
                                                alt={post.title}
                                                sx={{ objectFit: "cover" }}
                                            />
                                            <CardContent
                                                sx={{
                                                    position: "absolute",
                                                    bottom: 0,
                                                    left: 0,
                                                    right: 0,
                                                    background: "linear-gradient(transparent, rgba(0,0,0,0.8))",
                                                    color: "white",
                                                    p: 2,
                                                }}
                                            >
                                                <Typography variant="caption" sx={{ opacity: 0.9, display: "block", mb: 0.5 }}>
                                                    {post.newsletter}
                                                </Typography>
                                                <Typography variant="body2" sx={{ fontWeight: 600, lineHeight: 1.2, mb: 1 }}>
                                                    {post.title}
                                                </Typography>
                                                <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                                                    <Typography variant="caption" sx={{ opacity: 0.8 }}>
                                                        {post.readTime}
                                                    </Typography>
                                                    {post.badge && (
                                                        <Chip
                                                            label={post.badge}
                                                            size="small"
                                                            sx={{
                                                                bgcolor: "#FF6719",
                                                                color: "white",
                                                                fontSize: "10px",
                                                                height: "20px",
                                                            }}
                                                        />
                                                    )}
                                                </Box>
                                            </CardContent>
                                            {post.hasCloseButton && (
                                                <IconButton
                                                    sx={{
                                                        position: "absolute",
                                                        top: 8,
                                                        right: 8,
                                                        bgcolor: "rgba(0,0,0,0.5)",
                                                        color: "white",
                                                        width: 24,
                                                        height: 24,
                                                        "&:hover": { bgcolor: "rgba(0,0,0,0.7)" },
                                                    }}
                                                >
                                                    <Close sx={{ fontSize: 16 }} />
                                                </IconButton>
                                            )}
                                        </Box>
                                    </Card>
                                ))}
                            </Box>

                            {/* Navigation arrows */}
                            <IconButton
                                sx={{
                                    position: "absolute",
                                    left: -20,
                                    top: "50%",
                                    transform: "translateY(-50%)",
                                    bgcolor: "#333",
                                    color: "white",
                                    "&:hover": { bgcolor: "#555" },
                                }}
                            >
                                <ChevronLeft />
                            </IconButton>
                            <IconButton
                                sx={{
                                    position: "absolute",
                                    right: -20,
                                    top: "50%",
                                    transform: "translateY(-50%)",
                                    bgcolor: "#333",
                                    color: "white",
                                    "&:hover": { bgcolor: "#555" },
                                }}
                            >
                                <ChevronRight />
                            </IconButton>
                        </Box>

                        {/* What's on your mind section */}
                        <Paper
                            sx={{
                                bgcolor: "#2a2a2a",
                                border: "1px solid #333",
                                borderRadius: "12px",
                                p: 3,
                                mb: 4,
                            }}
                        >
                            <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                                <Avatar
                                    sx={{
                                        width: 40,
                                        height: 40,
                                        bgcolor: "#FFD700",
                                        color: "black",
                                    }}
                                >
                                    🌙
                                </Avatar>
                                <Typography variant="body1" sx={{ color: "#b0b0b0" }}>
                                    What's on your mind?
                                </Typography>
                            </Box>
                        </Paper>

                        {/* Posts Feed */}
                        <Box sx={{ maxWidth: 700 }}>
                            <Card sx={{ mb: 3, bgcolor: "#2a2a2a", border: "1px solid #333" }}>
                                <CardContent sx={{ p: 3 }}>
                                    <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", mb: 2 }}>
                                        <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                                            <Avatar src="/placeholder.svg?height=40&width=40" sx={{ width: 40, height: 40 }} />
                                            <Box>
                                                <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                                                    <Typography variant="subtitle2" sx={{ fontWeight: 600, color: "white" }}>
                                                        My Weekly Reflection
                                                    </Typography>
                                                    <Box sx={{ width: 6, height: 6, bgcolor: "#4A90E2", borderRadius: "50%" }} />
                                                </Box>
                                                <Typography variant="caption" sx={{ color: "#b0b0b0" }}>
                                                    Jun 20
                                                </Typography>
                                            </Box>
                                        </Box>
                                        <Button
                                            variant="outlined"
                                            size="small"
                                            sx={{
                                                color: "#FF6719",
                                                borderColor: "#FF6719",
                                                textTransform: "none",
                                                borderRadius: "16px",
                                                px: 2,
                                            }}
                                        >
                                            Subscribe
                                        </Button>
                                    </Box>

                                    <Typography variant="h6" sx={{ color: "white", fontWeight: 600, mb: 2 }}>
                                        You don't need to be perfect to return to Allah.
                                    </Typography>

                                    <Box sx={{ color: "white", lineHeight: 1.6, mb: 3 }}>
                                        <Typography paragraph>
                                            Come back broken. Come back dirty. Come back ashamed. Come back with sins heavier than your chest
                                            can carry.
                                        </Typography>
                                        <Typography paragraph>He already knows. And still, He waits.</Typography>
                                        <Typography paragraph>Not to expose you.</Typography>
                                        <Typography paragraph>But to forgive you.</Typography>
                                        <Typography paragraph>So cry. Regret. Beg.</Typography>
                                        <Typography paragraph>And then start again.</Typography>
                                        <Typography>Because the door of tawbah only closes... when you stop knocking.</Typography>
                                    </Box>

                                    <Box sx={{ display: "flex", alignItems: "center", gap: 3 }}>
                                        <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
                                            <IconButton size="small" sx={{ color: "#b0b0b0" }}>
                                                <FavoriteOutlined sx={{ fontSize: 18 }} />
                                            </IconButton>
                                            <Typography variant="caption" sx={{ color: "#b0b0b0" }}>
                                                1.2K
                                            </Typography>
                                        </Box>
                                        <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
                                            <IconButton size="small" sx={{ color: "#b0b0b0" }}>
                                                <ChatBubbleOutline sx={{ fontSize: 18 }} />
                                            </IconButton>
                                            <Typography variant="caption" sx={{ color: "#b0b0b0" }}>
                                                45
                                            </Typography>
                                        </Box>
                                        <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
                                            <IconButton size="small" sx={{ color: "#b0b0b0" }}>
                                                <ShareOutlined sx={{ fontSize: 18 }} />
                                            </IconButton>
                                            <Typography variant="caption" sx={{ color: "#b0b0b0" }}>
                                                89
                                            </Typography>
                                        </Box>
                                        <IconButton size="small" sx={{ ml: "auto", color: "#b0b0b0" }}>
                                            <MoreHoriz />
                                        </IconButton>
                                    </Box>
                                </CardContent>
                            </Card>
                        </Box>
                    </Container>

                    {/* Get app button */}
                    <Button
                        variant="contained"
                        sx={{
                            position: "fixed",
                            bottom: 20,
                            right: 20,
                            bgcolor: "#FF6719",
                            color: "white",
                            textTransform: "none",
                            borderRadius: "20px",
                            px: 3,
                            py: 1,
                            boxShadow: "0 4px 12px rgba(255, 103, 25, 0.3)",
                            "&:hover": {
                                bgcolor: "#e55a15",
                            },
                        }}
                    >
                        Get app
                    </Button>
                </Box>
            </Box>
        </ThemeProvider>
    )
}
