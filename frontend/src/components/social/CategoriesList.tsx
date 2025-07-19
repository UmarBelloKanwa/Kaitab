import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Chip from "@mui/material/Chip";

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

export default function CategoriesList() {
    return (
        <Box
            sx={{
                display: "flex",
                gap: { xs: 2, sm: 1 },
                py: 1,
                overflowX: "none",
                width: "97%",
                m: "0 auto",
                "&::-webkit-scrollbar": { display: "none" },
            }}
        >
            {categories.map((category, index) => (
                <Chip label={category}
                    key={category}
                    sx={{
                        color: index === 0 ? "white" : "#b0b0b0",
                        borderBottom: index === 0 ? "2px solid #452cb4ff" : "none",
                        borderRadius: 1,
                        py: 1,
                        flexShrink: 0,
                        "&:hover": {
                            bgcolor: "transparent",
                            color: "white",
                        },
                    }} />
            ))}
        </Box>
    )
}