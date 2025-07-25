"use client"
import React from "react"
import Box from "@mui/material/Box"
import Typography from "@mui/material/Typography"
import Tabs from "@mui/material/Tabs"
import Tab from "@mui/material/Tab"
import Avatar from "@mui/material/Avatar"
import Paper from "@mui/material/Paper"
import Link from "@mui/material/Link"
import Button from "@mui/material/Button"
import LightbulbOutlinedIcon from "@mui/icons-material/LightbulbOutlined"
import BookmarkBorderOutlinedIcon from "@mui/icons-material/BookmarkBorderOutlined"
import ShareOutlinedIcon from "@mui/icons-material/ShareOutlined"
import CheckCircleIcon from "@mui/icons-material/CheckCircle"
import Image from "next/image"
import AccountCircle from "@mui/icons-material/AccountCircle";

interface HighlightCardProps {
    user: {
        name: string
        handle: string
        avatar: string
        isVerified: boolean
    }
    date: string
    highlightText: string
    linkCard?: {
        image: string
        title: string
        url: string
    }
}

function HighlightCard({ user, date, highlightText, linkCard }: HighlightCardProps) {
    return (
        <Paper variant="outlined" sx={{ p: 2, mb: 2, borderRadius: 3, borderColor: "divider" }}>
            <Box sx={{ display: "flex", alignItems: "center", mb: 1.5 }}>
                <AccountCircle fontSize="large" sx={{ mr: 1 }} />
                <Typography variant="body2" sx={{ fontWeight: 500, display: "flex", alignItems: "center" }}>
                    {"James Clear"}{" "}
                    {user.isVerified && <CheckCircleIcon sx={{ fontSize: "0.8rem", color: "primary.main", ml: 0.5 }} />}
                    <Typography component="span" variant="body2" color="text.secondary" sx={{ ml: 0.5 }}>
                        {/*date*/}
                    </Typography>
                </Typography>
            </Box>
            <Typography variant="body1" sx={{ mb: linkCard ? 2 : 0 }}>
                {highlightText}
            </Typography>
            {linkCard && (
                <Paper
                    variant="outlined"
                    sx={{ display: "flex", borderRadius: "8px", overflow: "hidden", borderColor: "divider" }}
                >
                    <Box sx={{ width: 100, height: 100, flexShrink: 0 }}>
                        <Image
                            src={linkCard.image || "/placeholder.svg"}
                            alt={linkCard.title}
                            width={100}
                            height={100}
                            style={{ objectFit: "cover" }}
                        />
                    </Box>
                    <Box sx={{ p: 1.5, display: "flex", flexDirection: "column", justifyContent: "center" }}>
                        <Typography variant="body1" sx={{ fontWeight: 500, mb: 0.5 }}>
                            {linkCard.title}
                        </Typography>
                        <Link
                            href={linkCard.url}
                            target="_blank"
                            rel="noopener"
                            variant="caption"
                            color="text.secondary"
                            sx={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}
                        >
                            {linkCard.url}
                        </Link>
                    </Box>
                </Paper>
            )}
            <Box sx={{ display: "flex", justifyContent: "space-around", mt: 2, borderTop: 1, borderColor: "divider", pt: 1 }}>
                <Button startIcon={<LightbulbOutlinedIcon />} sx={{ color: "text.secondary", textTransform: "none" }}>
                    Insightful
                </Button>
                <Button startIcon={<BookmarkBorderOutlinedIcon />} sx={{ color: "text.secondary", textTransform: "none" }}>
                    Bookmark
                </Button>
                <Button startIcon={<ShareOutlinedIcon />} sx={{ color: "text.secondary", textTransform: "none" }}>
                    Share
                </Button>
            </Box>
        </Paper>
    )
}

export default function MainContent() {
    const [value, setValue] = React.useState(0)

    const handleChange = (event: React.SyntheticEvent, newValue: number) => {
        setValue(newValue)
    }

    const highlights = [
        {
            user: {
                name: "Bobby Powers",
                handle: "@bobby",
                avatar: "/placeholder.svg?height=32&width=32",
                isVerified: false,
            },
            date: "Jul 17, 2025",
            highlightText:
                "As the usage transitioned from desktop web to mobile, Apple basically just said, You can’t have a platform within a platform and you can’t have apps that use your stuff Email segmentation means splitting your subscriber list into smaller groups and sending them the most relevant content.This has many upsides: - send targeted content - understand your readers interestsAs the usage transitioned from desktop web to mobile, Apple basically just said, You can’t have a platform within a platform and you can’t have apps that use your stuff Email segmentation means splitting your subscriber list into smaller groups and sending them the most relevant content.This has many upsides: \n- send targeted content\n - understand your readers interests",
            linkCard: undefined, // No link card for this one
        },
        {
            user: {
                name: "Bobby Powers",
                handle: "@bobby",
                avatar: "/placeholder.svg?height=32&width=32",
                isVerified: false,
            },
            date: "Jul 17, 2025",
            highlightText:
                "As the usage transitioned from desktop web to mobile, Apple basically just said, You can’t have a platform within a platform and you can’t have apps that use your stuff Email segmentation means splitting your subscriber list into smaller groups and sending them the most relevant content.This has many upsides: - send targeted content - understand your readers interestsAs the usage transitioned from desktop web to mobile, Apple basically just said, You can’t have a platform within a platform and you can’t have apps that use your stuff Email segmentation means splitting your subscriber list into smaller groups and sending them the most relevant content.This has many upsides: \n- send targeted content\n - understand your readers interests",
            linkCard: undefined, // No link card for this one
        },
    ]

    return (
        <Box sx={{ flexGrow: 1, p: 1, pt: 0, mx: "auto", }}>
            <Box>
                {highlights.map((highlight, index) => (
                    <HighlightCard key={index} {...highlight} />
                ))}
            </Box>
        </Box>
    )
}
