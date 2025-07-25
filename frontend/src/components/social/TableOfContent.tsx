"use client"

import React, { useState, useMemo } from "react"
import { Box, TextField, InputAdornment, Typography, CssBaseline } from "@mui/material"
import { Search as SearchIcon } from "@mui/icons-material";
import { List, ListItemButton, ListItemIcon, ListItemText, Collapse } from "@mui/material"
import { ExpandLess, ExpandMore, ArticleOutlined as ArticleIcon } from "@mui/icons-material"

interface TableOfContentsItem {
  title: string
  url: string
  items?: TableOfContentsItem[]
  isActive?: boolean
}

const tocData: TableOfContentsItem[] = [
  {
    title: "Getting Started",
    url: "#",
    items: [
      { title: "Installation", url: "#" },
      { title: "Project Structure", url: "#" },
    ],
  },
  {
    title: "Building Your Application",
    url: "#",
    items: [
      { title: "Routing", url: "#" },
      { title: "Data Fetching", url: "#", isActive: true },
      { title: "Rendering", url: "#" },
      { title: "Caching", url: "#" },
      { title: "Styling", url: "#" },
      { title: "Optimizing", url: "#" },
      { title: "Configuring", url: "#" },
      { title: "Testing", url: "#" },
      { title: "Authentication", url: "#" },
      { title: "Deploying", url: "#" },
      { title: "Upgrading", url: "#" },
      { title: "Examples", url: "#" },
    ],
  },
  {
    title: "API Reference",
    url: "#",
    items: [
      { title: "Components", url: "#" },
      { title: "File Conventions", url: "#" },
      { title: "Functions", url: "#" },
      { title: "next.config.js Options", url: "#" },
      { title: "CLI", url: "#" },
      { title: "Edge Runtime", url: "#" },
    ],
  },
  {
    title: "Architecture",
    url: "#",
    items: [
      { title: "Accessibility", url: "#" },
      { title: "Fast Refresh", url: "#" },
      { title: "Next.js Compiler", url: "#" },
      { title: "Supported Browsers", url: "#" },
      { title: "Turbopack", url: "#" },
    ],
  },
  {
    title: "Community",
    url: "#",
    items: [{ title: "Contribution Guide", url: "#" }],
  },
]

// Recursive function to filter items based on search query
const filterTocItems = (items: TableOfContentsItem[], query: string): TableOfContentsItem[] => {
  if (!query) return items

  const lowerCaseQuery = query.toLowerCase()
  const filtered: TableOfContentsItem[] = []

  for (const item of items) {
    const matchesSelf = item.title.toLowerCase().includes(lowerCaseQuery)
    const filteredChildren = item.items ? filterTocItems(item.items, query) : []

    if (matchesSelf || filteredChildren.length > 0) {
      filtered.push({
        ...item,
        items: filteredChildren,
      })
    }
  }
  return filtered
}

export default function TableOfContents() {
  const [searchQuery, setSearchQuery] = useState("")

  const handleSearchChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setSearchQuery(event.target.value)
  }

  const filteredTocData = useMemo(() => {
    return filterTocItems(tocData, searchQuery)
  }, [searchQuery])

  return (
    <Box
      sx={{
        width: "100%",
        maxWidth: "100%",
        bgcolor: "background.paper",
        boxShadow: 3,
        borderRadius: 2,
        overflow: "hidden",
        display: "flex",
        flexDirection: "column",
        height: "100%",
        mt: 0,
        p: 1,
        border: "1px solid rgba(33, 19, 116, 0.3)",
        py: 2,
        pt: 0,
      }}
    >
      <Box sx={{ p: 2, px: 1, borderBottom: "1px solid", borderColor: "divider" }}>
        <Typography variant="h6" component="h6" sx={{ mb: 1, mt: 0, fontWeight: "bold" }}>
          Table of contents
        </Typography>
        <TextField
          placeholder="Search"
          size="small"
          value={searchQuery}
          onChange={handleSearchChange}
          sx={{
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
                <SearchIcon sx={{ color: "#b0b0b0" }} />
              </InputAdornment>
            ),
          }}
        />

      </Box>
      <Box sx={{ flexGrow: 1, overflowY: "auto" }}>
        <TocList items={filteredTocData} searchQuery={searchQuery} />
      </Box>
    </Box>
  )
}


interface TableOfContentsItem {
  title: string
  url: string
  items?: TableOfContentsItem[]
  isActive?: boolean // For highlighting the active item
}

interface TocListProps {
  items: TableOfContentsItem[]
  searchQuery: string
  level?: number
}

// Helper function to highlight text
const highlightText = (text: string, query: string) => {
  if (!query) return text
  const parts = text.split(new RegExp(`(${query})`, "gi"))
  return (
    <>
      {parts.map((part, i) =>
        part.toLowerCase() === query.toLowerCase() ? (
          <span key={i} style={{ backgroundColor: "yellow", fontWeight: "bold" }}>
            {part}
          </span>
        ) : (
          part
        ),
      )}
    </>
  )
}

const TocList: React.FC<TocListProps> = ({ items, searchQuery, level = 0 }) => {
  const [openStates, setOpenStates] = useState<{ [key: string]: boolean }>({})

  const handleClick = (title: string) => {
    setOpenStates((prev) => ({ ...prev, [title]: !prev[title] }))
  }

  return (
    <List component="nav" disablePadding>
      {items.map((item) => (
        <React.Fragment key={item.title}>
          <ListItemButton
            onClick={() => item.items && handleClick(item.title)}
            href={item.url}
            sx={{
              pl: level * 2 + 2, // Indent based on level
              backgroundColor: item.isActive ? "rgba(0, 0, 0, 0.04)" : "transparent",
              "&:hover": {
                backgroundColor: "rgba(0, 0, 0, 0.04)",
              },
            }}
          >
            <ListItemIcon sx={{ minWidth: 32 }}>
              <ArticleIcon fontSize="small" />
            </ListItemIcon>
            <ListItemText primary={highlightText(item.title, searchQuery)} />
            {item.items && (openStates[item.title] ? <ExpandLess /> : <ExpandMore />)}
          </ListItemButton>
          {item.items && (
            <Collapse in={openStates[item.title] || searchQuery.length > 0} timeout="auto" unmountOnExit>
              <TocList items={item.items} searchQuery={searchQuery} level={level + 1} />
            </Collapse>
          )}
        </React.Fragment>
      ))}
    </List>
  )
}