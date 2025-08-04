"use client"
import React from "react"
import Box from "@mui/material/Box"
import Typography from "@mui/material/Typography"
import Paper from "@mui/material/Paper"
import Link from "@mui/material/Link"
import Button from "@mui/material/Button"
import LightbulbOutlinedIcon from "@mui/icons-material/LightbulbOutlined"
import BookmarkBorderOutlinedIcon from "@mui/icons-material/BookmarkBorderOutlined"
import ShareOutlinedIcon from "@mui/icons-material/ShareOutlined"
import CheckCircleIcon from "@mui/icons-material/CheckCircle"
import Image from "next/image"
import AccountCircle from "@mui/icons-material/AccountCircle"

interface HighlightCardProps {
    title: string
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
    comments?: string[]
}

function HighlightCard(props: HighlightCardProps) {
    const { title, user, date, highlightText, linkCard, comments = [] } = props

    return (
        <Paper variant="outlined" sx={{ p: 2, mb: 2, borderRadius: 3, borderColor: "divider" }}>
            {/* User + Meta */}
            <Box sx={{ display: "flex", alignItems: "center", mb: 1.5 }}>
                <AccountCircle fontSize="large" sx={{ mr: 1 }} />
                <Box>
                    <Typography variant="body2" sx={{ fontWeight: 500, display: "flex", alignItems: "center" }}>
                        {user.name}
                        {user.isVerified && (
                            <CheckCircleIcon sx={{ fontSize: "0.8rem", color: "primary.main", ml: 0.5 }} />
                        )}
                    </Typography>
                    <Typography component="span" variant="caption" color="text.secondary">
                        {date}
                    </Typography>
                </Box>
            </Box>

            {/* Post Title */}
            <Typography variant="h6" sx={{ fontWeight: 600, mb: 1 }}>
                {title}
            </Typography>

            {/* Highlight Text */}
            <Typography variant="body1" sx={{ whiteSpace: "pre-line", mb: linkCard ? 2 : 0, textAlign: "justify" }}>
                {highlightText}
            </Typography>

            {/* Optional Link Card */}
            {linkCard && (
                <Paper
                    variant="outlined"
                    sx={{ display: "flex", borderRadius: "8px", overflow: "hidden", borderColor: "divider", mt: 2 }}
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

            {/* Buttons */}
            <Box
                sx={{
                    display: "flex",
                    justifyContent: "space-around",
                    mt: 2,
                    borderTop: 1,
                    borderColor: "divider",
                    pt: 1,
                }}
            >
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

            {/* Comments */}
            {comments.length > 0 && (
                <Box sx={{ mt: 2, borderTop: 1, pt: 1 }}>
                    <Typography variant="subtitle2" sx={{ mb: 1 }}>
                        Comments
                    </Typography>
                    {comments.map((comment, index) => (
                        <Typography key={index} variant="body2" sx={{ mb: 0.5 }}>
                            - {comment}
                        </Typography>
                    ))}
                </Box>
            )}
        </Paper>
    )
}

export default function MainContent() {
    const highlights: HighlightCardProps[] = [
        {
            title: "Small Habits Make Big Differences",
            user: {
                name: "Atomic Habits",
                handle: "@jamesclear",
                avatar: "/placeholder.svg",
                isVerified: true,
            },
            date: "Aug 4, 2025",
            highlightText:
                `James Clear explains that habits are the compound interest of self-improvement. Just like your money multiplies when you invest it, small actions—repeated consistently—multiply over time to create powerful change.

       He uses this quote to illustrate the point:
“Habits are the compound interest of self-improvement.”
At first, results are invisible. You go to the gym once—no change. Eat a salad—no visible impact. But over weeks and months, these small actions stack up, and the results become undeniable.

Clear writes:
“You should be far more concerned with your current trajectory than with your current results.”

He emphasizes that your current habits are shaping your future, whether you notice it or not.
       `
        },
        {
            title: "Focus on Identity, Not Goals",
            user: {
                name: "Atomic Habits",
                handle: "@jamesclear",
                avatar: "/placeholder.svg",
                isVerified: true,
            },
            date: "Aug 3, 2025",
            highlightText:
                "The most effective way to change your habits is to focus not on what you want to achieve, but on who you wish to become.",

        },
    ]

    return (
        <Box sx={{ flexGrow: 1, p: 1, pt: 0, mx: "auto" }}>
            {highlights.map((highlight, index) => (
                <HighlightCard key={index} {...highlight} />
            ))}
        </Box>
    )
}
