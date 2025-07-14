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
} from "@mui/material"
import {
  Search,
  FavoriteOutlined,
  ChatBubbleOutline,
  ShareOutlined,
  BookmarkBorderOutlined,
  MoreHoriz,
  Home,
  Apps,
  Chat,
  Notifications,
  Add,
  Menu as MenuIcon,
  Close,
} from "@mui/icons-material"
import { ThemeProvider, createTheme } from "@mui/material/styles"
import { useState } from "react"

const theme = createTheme({
  palette: {
    primary: {
      main: "#FF6719",
    },
    secondary: {
      main: "#1976d2",
    },
  },
  typography: {
    fontFamily: '"Inter", "Helvetica", "Arial", sans-serif',
  },
  breakpoints: {
    values: {
      xs: 0,
      sm: 600,
      md: 900,
      lg: 1200,
      xl: 1536,
    },
  },
})

const categories = [
  "Home",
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
  "Health Politics",
  "Fashion & Beauty",
]

const featuredPosts = [
  {
    id: 1,
    title: "The Warning with Steve Schmidt",
    subtitle: "This past week's commentaries",
    author: "Steve Schmidt",
    readTime: "1m read",
    image: "/placeholder.svg?height=120&width=200",
    color: "#2E5266",
  },
  {
    id: 2,
    title: "Steady",
    subtitle: "Live Aid Anniversary",
    author: "Dan Rather",
    readTime: "2m read",
    image: "/placeholder.svg?height=120&width=200",
    color: "#4A4A4A",
  },
  {
    id: 3,
    title: "MeidasTouch Network",
    subtitle: "URGENT MESSAGE From Meidas...",
    author: "Ben Meiselas",
    readTime: "3m read",
    image: "/placeholder.svg?height=120&width=200",
    color: "#1B4332",
  },
  {
    id: 4,
    title: "Silver Bulletin",
    subtitle: "How popular is Elon Musk?",
    author: "Nate Silver",
    readTime: "2m read",
    image: "/placeholder.svg?height=120&width=200",
    color: "#4C2A85",
  },
  {
    id: 5,
    title: "The Corner by...",
    subtitle: "God's Etch-a-Sketch",
    author: "David French",
    readTime: "3m read",
    image: "/placeholder.svg?height=120&width=200",
    color: "#DC2626",
  },
]

const posts = [
  {
    id: 1,
    author: {
      name: "gor",
      avatar: "/placeholder.svg?height=40&width=40",
      time: "7d",
    },
    content:
      "i think we were meant to live slower than this. to grow tomatoes. to take afternoon walks. to cry without apologizing for it. to be bad at things and still do them. we weren't designed for constant achievement. we were meant for moments. small, soft, nothing-special moments that somehow mean everything.",
    likes: "25.4K",
    comments: "241",
    shares: "3.7K",
  },
  {
    id: 2,
    author: {
      name: "juliet",
      avatar: "/placeholder.svg?height=40&width=40",
      time: "Jun 17",
    },
    content:
      'social media really has you convinced that 2 subscribers isnt a lot. if 2 people came up to me and shook my hand and said "hey i really liked your essay" i would cry tears of joy and ask if i can send them money',
    likes: "42.5K",
    comments: "370",
    shares: "2.5K",
  },
  {
    id: 3,
    author: {
      name: "Tempe Zucker",
      avatar: "/placeholder.svg?height=40&width=40",
      time: "Jun 26",
    },
    content: "Yes absolutely",
    likes: "1.2K",
    comments: "45",
    shares: "89",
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
  const isTablet = useMediaQuery(muiTheme.breakpoints.down("lg"))
  const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false)
  const [searchOpen, setSearchOpen] = useState(false)

  const handleDrawerToggle = () => {
    setMobileDrawerOpen(!mobileDrawerOpen)
  }

  const sidebarContent = (
    <List sx={{ p: 1 }}>
      {sidebarItems.map((item, index) => (
        <ListItem key={index} disablePadding sx={{ mb: 1 }}>
          <ListItemButton
            sx={{
              minHeight: 48,
              justifyContent: "center",
              px: 2,
              borderRadius: "8px",
              bgcolor: item.active ? "#FF6719" : "transparent",
              color: item.active ? "white" : "#666",
              "&:hover": {
                bgcolor: item.active ? "#FF6719" : "#f5f5f5",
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
    <ThemeProvider theme={theme}>
      <Box sx={{ display: "flex", minHeight: "100vh" }}>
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
                bgcolor: "white",
                borderRight: "1px solid #e0e0e0",
                top: 64,
                height: "calc(100vh - 64px)",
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
                bgcolor: "white",
              },
            }}
          >
            <Box sx={{ p: 2, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <Typography variant="h6" sx={{ fontWeight: 600 }}>
                Navigation
              </Typography>
              <IconButton onClick={handleDrawerToggle}>
                <Close />
              </IconButton>
            </Box>
            <Divider />
            <List sx={{ p: 1 }}>
              {sidebarItems.map((item, index) => (
                <ListItem key={index} disablePadding sx={{ mb: 1 }}>
                  <ListItemButton
                    sx={{
                      borderRadius: "8px",
                      bgcolor: item.active ? "#FF6719" : "transparent",
                      color: item.active ? "white" : "#666",
                      "&:hover": {
                        bgcolor: item.active ? "#FF6719" : "#f5f5f5",
                      },
                    }}
                    onClick={() => setMobileDrawerOpen(false)}
                  >
                    <ListItemIcon sx={{ color: "inherit" }}>{item.icon}</ListItemIcon>
                    <Typography>{item.label}</Typography>
                  </ListItemButton>
                </ListItem>
              ))}
            </List>
          </Drawer>
        )}

        {/* Main Content */}
        <Box sx={{ flexGrow: 1, bgcolor: "#fafafa", ml: isMobile ? 0 : "60px" }}>
          {/* Header */}
          <AppBar position="static" sx={{ bgcolor: "white", boxShadow: 1 }}>
            <Toolbar sx={{ justifyContent: "space-between", px: { xs: 1, sm: 2 } }}>
              <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                {isMobile && (
                  <IconButton onClick={handleDrawerToggle} sx={{ color: "black" }}>
                    <MenuIcon />
                  </IconButton>
                )}
                <Box sx={{ width: 24, height: 24, bgcolor: "#FF6719", borderRadius: "4px" }} />
                <Typography variant="h6" sx={{ color: "black", fontWeight: 600, display: { xs: "none", sm: "block" } }}>
                  Home
                </Typography>
              </Box>

              {/* Desktop Search */}
              {!isMobile && (
                <TextField
                  placeholder="Search Substack"
                  size="small"
                  sx={{
                    width: { md: 300, lg: 400 },
                    "& .MuiOutlinedInput-root": {
                      bgcolor: "#f5f5f5",
                      borderRadius: "20px",
                    },
                  }}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <Search sx={{ color: "#666" }} />
                      </InputAdornment>
                    ),
                  }}
                />
              )}

              {/* Mobile Search Icon */}
              {isMobile && (
                <IconButton onClick={() => setSearchOpen(!searchOpen)} sx={{ color: "black" }}>
                  <Search />
                </IconButton>
              )}

              <Box sx={{ display: "flex", gap: { xs: 1, sm: 2 } }}>
                <Button sx={{ color: "black", textTransform: "none", display: { xs: "none", sm: "block" } }}>
                  Sign in
                </Button>
                <Button
                  variant="contained"
                  sx={{
                    bgcolor: "#FF6719",
                    textTransform: "none",
                    borderRadius: "20px",
                    px: { xs: 2, sm: 3 },
                    fontSize: { xs: "0.875rem", sm: "1rem" },
                  }}
                >
                  {isMobile ? "Join" : "Create account"}
                </Button>
              </Box>
            </Toolbar>

            {/* Mobile Search Bar */}
            {isMobile && searchOpen && (
              <Box sx={{ p: 2, borderTop: "1px solid #e0e0e0" }}>
                <TextField
                  placeholder="Search Substack"
                  size="small"
                  fullWidth
                  autoFocus
                  sx={{
                    "& .MuiOutlinedInput-root": {
                      bgcolor: "#f5f5f5",
                      borderRadius: "20px",
                    },
                  }}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <Search sx={{ color: "#666" }} />
                      </InputAdornment>
                    ),
                  }}
                />
              </Box>
            )}
          </AppBar>

          {/* Navigation Categories */}
          <Box sx={{ bgcolor: "white", borderBottom: "1px solid #e0e0e0" }}>
            <Container maxWidth="xl" sx={{ px: { xs: 1, sm: 2 } }}>
              <Box
                sx={{
                  display: "flex",
                  gap: { xs: 2, sm: 3 },
                  py: 1,
                  overflowX: "auto",
                  "&::-webkit-scrollbar": { display: "none" },
                }}
              >
                {categories.map((category, index) => (
                  <Chip
                    key={category}
                    label={category}
                    variant={index === 0 ? "filled" : "outlined"}
                    size={isMobile ? "small" : "medium"}
                    sx={{
                      bgcolor: index === 0 ? "black" : "transparent",
                      color: index === 0 ? "white" : "black",
                      borderColor: index === 0 ? "black" : "#ccc",
                      borderRadius: "16px",
                      flexShrink: 0,
                      "&:hover": {
                        bgcolor: index === 0 ? "black" : "#f5f5f5",
                      },
                    }}
                  />
                ))}
              </Box>
            </Container>
          </Box>

          <Container maxWidth="xl" sx={{ py: { xs: 2, sm: 3 }, px: { xs: 1, sm: 2 } }}>
            {/* Featured Posts Carousel */}
            <Box sx={{ mb: { xs: 3, sm: 4 } }}>
              <Box
                sx={{ display: "flex", gap: 2, overflowX: "auto", pb: 2, "&::-webkit-scrollbar": { display: "none" } }}
              >
                {featuredPosts.map((post) => (
                  <Card
                    key={post.id}
                    sx={{
                      minWidth: { xs: 240, sm: 280 },
                      height: { xs: 140, sm: 160 },
                      position: "relative",
                      bgcolor: post.color,
                      color: "white",
                      cursor: "pointer",
                      flexShrink: 0,
                      "&:hover": {
                        transform: "translateY(-2px)",
                        transition: "transform 0.2s",
                      },
                    }}
                  >
                    <CardContent
                      sx={{
                        p: { xs: 1.5, sm: 2 },
                        height: "100%",
                        display: "flex",
                        flexDirection: "column",
                        justifyContent: "space-between",
                      }}
                    >
                      <Box>
                        <Typography
                          variant="body2"
                          sx={{ opacity: 0.9, mb: 1, fontSize: { xs: "0.75rem", sm: "0.875rem" } }}
                        >
                          {post.title}
                        </Typography>
                        <Typography
                          variant="h6"
                          sx={{ fontWeight: 600, lineHeight: 1.2, fontSize: { xs: "1rem", sm: "1.25rem" } }}
                        >
                          {post.subtitle}
                        </Typography>
                      </Box>
                      <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <Typography variant="caption" sx={{ opacity: 0.8 }}>
                          {post.readTime}
                        </Typography>
                        <IconButton size="small" sx={{ color: "white" }}>
                          <MoreHoriz />
                        </IconButton>
                      </Box>
                    </CardContent>
                  </Card>
                ))}
              </Box>
            </Box>

            {/* Hero Section */}
            <Paper
              sx={{
                bgcolor: "#0F7B6C",
                color: "white",
                borderRadius: "12px",
                p: { xs: 3, sm: 4, md: 6 },
                mb: { xs: 3, sm: 4 },
                textAlign: "center",
                position: "relative",
                overflow: "hidden",
              }}
            >
              <Typography
                variant="h3"
                sx={{
                  fontWeight: 700,
                  mb: 3,
                  fontSize: { xs: "1.75rem", sm: "2.5rem", md: "3rem" },
                  lineHeight: 1.2,
                }}
              >
                The app for independent voices
              </Typography>
              <Box
                sx={{
                  display: "flex",
                  gap: 2,
                  justifyContent: "center",
                  flexDirection: { xs: "column", sm: "row" },
                  alignItems: "center",
                }}
              >
                <Button
                  variant="contained"
                  sx={{
                    bgcolor: "#FF6719",
                    color: "white",
                    textTransform: "none",
                    borderRadius: "20px",
                    px: { xs: 3, sm: 4 },
                    py: 1.5,
                    fontSize: { xs: "14px", sm: "16px" },
                    width: { xs: "100%", sm: "auto" },
                    maxWidth: { xs: "200px", sm: "none" },
                  }}
                >
                  Get started
                </Button>
                <Button
                  variant="outlined"
                  sx={{
                    borderColor: "white",
                    color: "white",
                    textTransform: "none",
                    borderRadius: "20px",
                    px: { xs: 3, sm: 4 },
                    py: 1.5,
                    fontSize: { xs: "14px", sm: "16px" },
                    width: { xs: "100%", sm: "auto" },
                    maxWidth: { xs: "200px", sm: "none" },
                  }}
                >
                  Learn more
                </Button>
              </Box>
            </Paper>

            {/* Posts Feed */}
            <Box sx={{ maxWidth: { xs: "100%", md: 600 }, mx: "auto" }}>
              {posts.map((post, index) => (
                <Box key={post.id}>
                  <Card sx={{ mb: 3, boxShadow: "none", border: "none" }}>
                    <CardContent sx={{ p: { xs: 2, sm: 3 } }}>
                      <Box
                        sx={{
                          display: "flex",
                          justifyContent: "space-between",
                          alignItems: "flex-start",
                          mb: 2,
                          flexDirection: { xs: "column", sm: "row" },
                          gap: { xs: 2, sm: 0 },
                        }}
                      >
                        <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                          <Avatar src={post.author.avatar} sx={{ width: 40, height: 40 }} />
                          <Box>
                            <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                              {post.author.name}
                            </Typography>
                            <Typography variant="caption" sx={{ color: "#666" }}>
                              {post.author.time}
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
                            alignSelf: { xs: "flex-start", sm: "auto" },
                          }}
                        >
                          Subscribe
                        </Button>
                      </Box>

                      <Typography
                        variant="body1"
                        sx={{ mb: 3, lineHeight: 1.6, fontSize: { xs: "0.875rem", sm: "1rem" } }}
                      >
                        {post.content}
                      </Typography>

                      <Box sx={{ display: "flex", alignItems: "center", gap: { xs: 2, sm: 3 }, flexWrap: "wrap" }}>
                        <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
                          <IconButton size="small">
                            <FavoriteOutlined sx={{ fontSize: 18 }} />
                          </IconButton>
                          <Typography variant="caption">{post.likes}</Typography>
                        </Box>
                        <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
                          <IconButton size="small">
                            <ChatBubbleOutline sx={{ fontSize: 18 }} />
                          </IconButton>
                          <Typography variant="caption">{post.comments}</Typography>
                        </Box>
                        <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
                          <IconButton size="small">
                            <ShareOutlined sx={{ fontSize: 18 }} />
                          </IconButton>
                          <Typography variant="caption">{post.shares}</Typography>
                        </Box>
                        <IconButton size="small" sx={{ ml: "auto" }}>
                          <BookmarkBorderOutlined sx={{ fontSize: 18 }} />
                        </IconButton>
                      </Box>
                    </CardContent>
                  </Card>
                  {index < posts.length - 1 && <Divider sx={{ my: 2 }} />}
                </Box>
              ))}
            </Box>
          </Container>
        </Box>
      </Box>
    </ThemeProvider>
  )
}
