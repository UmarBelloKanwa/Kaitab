"use client"
import React from "react"
import Box from "@mui/material/Box"
import Typography from "@mui/material/Typography"
import Tabs from "@mui/material/Tabs"
import Tab from "@mui/material/Tab"
import Avatar from "@mui/material/Avatar"
import Link from "@mui/material/Link"
import CheckCircleIcon from "@mui/icons-material/CheckCircle"
import KeyboardArrowDownIcon from "@mui/icons-material/KeyboardArrowDown"
import Image from "next/image"
import AccountCircle from "@mui/icons-material/AccountCircle";

interface CommunityHighlightItemProps {
  user: {
    name: string
    handle: string
    avatar: string
    isVerified: boolean
  }
  highlightsCount: number
  highlightText: string
  highlightColor: "blue" | "yellow"
}

function CommunityHighlightItem({ user, highlightsCount, highlightText, highlightColor }: CommunityHighlightItemProps) {
  return (
    <Box sx={{ mb: 2 }}>
      <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between", mb: 1 }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
          <AccountCircle />
          <Box>
            <Typography variant="body2" sx={{ fontWeight: 500, display: "flex", alignItems: "center" }}>
              {user.name}{" "}
              {user.isVerified && <CheckCircleIcon sx={{ fontSize: "0.7rem", color: "primary.main", ml: 0.25 }} />}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              {user.handle}
            </Typography>
          </Box>
        </Box>
        <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
          <Typography variant="caption" color="text.secondary">
            {highlightsCount} Highlights
          </Typography>
          <Link
            href="#"
            underline="none"
            sx={{ display: "flex", alignItems: "center", fontSize: "0.75rem", color: "text.secondary" }}
          >
            Show All <KeyboardArrowDownIcon sx={{ fontSize: "1rem" }} />
          </Link>
        </Box>
      </Box>
      <Box sx={{ display: "flex", alignItems: "flex-start", gap: 1 }}>
        <Box
          sx={{
            width: 3,
            height: "auto",
            minHeight: 20, // Ensure minimum height for the bar
            bgcolor: highlightColor === "blue" ? "primary.main" : "#FFD700", // Yellow for the second highlight
            borderRadius: "2px",
            mt: "2px", // Slight top margin to align with text baseline
          }}
        />
        <Typography variant="body2" sx={{ flexGrow: 1 }}>
          {highlightText}
        </Typography>
      </Box>
    </Box>
  )
}

export default function RightSidebar() {
  const [value, setValue] = React.useState(0)

  const handleChange = (event: React.SyntheticEvent, newValue: number) => {
    setValue(newValue)
  }

  const communityHighlights = [
    {
      user: { name: "Kei Watanabe", handle: "@kei", avatar: "/placeholder.svg?height=28&width=28", isVerified: true },
      highlightsCount: 2,
      highlightText:
        "As the usage transitioned from desktop web to mobile, Apple basically just said, “You can’t have a platform within a platform and you can’t have apps that use your stuff”.",
      highlightColor: "blue",
    },
    {
      user: { name: "Mark Kim", handle: "@markkim", avatar: "/placeholder.svg?height=28&width=28", isVerified: false },
      highlightsCount: 5,
      highlightText: "ads business goes a lot better.",
      highlightColor: "yellow",
    },
    {
      user: { name: "Mark Kim", handle: "@markkim_", avatar: "/placeholder.svg?height=28&width=28", isVerified: false },
      highlightsCount: 1,
      highlightText: "The most important thing is to be able to communicate with your customers.",
      highlightColor: "blue",
    },
  ]

  return (
    <Box
      sx={{
        p: 3,
        pt: 0,
        borderLeft: 1,
        borderColor: "divider",

        height: "100%", // Ensure it takes full height of its grid cell
        overflowY: "auto", // Allow scrolling if content overflows
        display: { xs: "none", md: "block" }, // Hidden on xs/sm, visible on md and up
      }}
    >
      <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>
        Comments
      </Typography>
      <Box sx={{ borderBottom: 1, borderColor: "divider", mb: 2 }}>
        <Tabs value={value} onChange={handleChange} aria-label="community insights tabs">
          <Tab label="Highlights" sx={{ textTransform: "none" }} />
          <Tab label="Top Highlights" sx={{ textTransform: "none" }} />
        </Tabs>
      </Box>
      <Box>
        {communityHighlights.map((item, index) => (
          <CommunityHighlightItem key={index} {...item} />
        ))}
      </Box>
    </Box>
  )
}
