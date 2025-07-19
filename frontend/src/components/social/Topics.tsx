"use client"
import Box from "@mui/material/Box"
import Typography from "@mui/material/Typography"
import Chip from "@mui/material/Chip"
import Link from "@mui/material/Link"
import Avatar from "@mui/material/Avatar"
import Button from "@mui/material/Button"
import EditOutlinedIcon from "@mui/icons-material/EditOutlined"
import CheckCircleIcon from "@mui/icons-material/CheckCircle"
import Image from "next/image";
import AccountCircle from "@mui/icons-material/AccountCircle";
import Paper from "@mui/material/Paper";

interface TopicSectionProps {
  title: string
  topics: string[]
  showEdit?: boolean
}

function TopicSection({ title, topics, showEdit = false }: TopicSectionProps) {
  return (
    <Box sx={{ mb: 2, }}>
      <Box sx={{ display: "flex", alignItems: "center", mb: 1 }}>
        <Typography variant="h6" sx={{ fontWeight: 600 }}>
          {title}
        </Typography>
        {showEdit && (
          <Link
            href="#"
            underline="none"
            sx={{ ml: 1, fontSize: "0.875rem", color: "primary.main" }}
          >
            Edit
          </Link>
        )}
      </Box>
      <Box sx={{ display: "flex", flexWrap: "wrap", gap: 1 }}>
        {topics.map((topic) => (
          <Chip key={topic} label={topic} variant="outlined" />
        ))}
      </Box>
    </Box>
  )
}

interface WhoToFollowCardProps {
  name: string
  handle: string
  avatarSrc: string
  isVerified: boolean
}

function WhoToFollowCard({ name, handle, avatarSrc, isVerified }: WhoToFollowCardProps) {
  return (
    <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", mb: 0 }}>
      <Box sx={{ display: "flex", alignItems: "center", gap: 1.5 }}>
        <AccountCircle
          fontSize="large"
        />
        <Box>
          <Typography variant="body1" sx={{ fontWeight: 500, display: "flex", alignItems: "center" }}>
            {name} {isVerified && <CheckCircleIcon sx={{ fontSize: "0.9rem", color: "primary.main", ml: 0.5 }} />}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {handle}
          </Typography>
        </Box>
      </Box>
      <Button
        variant="outlined"
        size="small"
        sx={{ textTransform: "none", borderRadius: "20px", borderColor: "primary.main", color: "primary.main" }}
      >
        Follow
      </Button>
    </Box>
  )
}

export default function LeftSidebar() {
  const yourTopics = ["AI", "Learning", "Product Management", "Productivity", "Thinking", "Knowledge", "Philosophy"]
  const recommendedTopics = [
    "Reading",
    "Writing",
    "Life Lessons",
    "Knowledge Management",
    "Note-taking",
    "Psychology",
    "Creativity",
  ]
  const whoToFollow = [
    {
      name: "Jack Carney",
      handle: "@4rvqkeotvuva82x6",
      avatar: "/placeholder.svg?height=40&width=40",
      isVerified: true,
    },
    { name: "Tara H", handle: "@THLiterary", avatar: "/placeholder.svg?height=40&width=40", isVerified: true },
    { name: "Vivian Cheng", handle: "@vcheng11", avatar: "/placeholder.svg?height=40&width=40", isVerified: true },
  ]

  return (
    // <Paper variant="outlined" sx={{ borderRadius: 3, }}>
    <Box
      sx={{
        px: 3,
        py: 2,
        width: "100%",
        height: "100%", // Ensure it takes full height of its grid cell
        overflowY: "auto", // Allow scrolling if content overflows
        display: { xs: "none", md: "block" }, // Hidden on xs, visible on md and up
      }}
    >
      <TopicSection title="Your Topics" topics={yourTopics} showEdit />
      <TopicSection title="Recommended Topics" topics={recommendedTopics} />
      <Box sx={{ mt: 2 }}>
        <Typography variant="h6" sx={{ fontWeight: 600, mb: 1 }}>
          Who to Follow
        </Typography>
        {whoToFollow.map((user, index) => (
          <WhoToFollowCard
            key={index}
            name={user.name}
            handle={user.handle}
            avatarSrc={user.avatar}
            isVerified={user.isVerified}
          />
        ))}
      </Box>
    </Box>
    // </Paper>
  )
}
