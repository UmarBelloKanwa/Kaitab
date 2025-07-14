"use client"

import {
    Box,
    Container,
    Typography,
} from "@mui/material"
import Button from '@mui/material/Button';
import AccountIcon from "@mui/icons-material/AccountCircle";
import AskInput from "@/components/ask/QuestionInput";
import Link from "@mui/material/Link";

export default function AskInterface() {
    return (
        <Box
            sx={{
                minHeight: "100vh",
                display: "flex",
                flexDirection: "column",
            }}
        >   <Box
            sx={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                p: 2,
            }}
        >
                <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>

                </Box>

                <Button
                    startIcon={<AccountIcon fontSize="large" />}
                    LinkComponent={Link}
                    href="/log-in"
                    sx={{
                        color: "#f8fafc",
                        borderColor: "none",
                        backgroundColor: "rgb(28, 70, 129)",
                        borderRadius: "8px",
                        textTransform: "none",
                        px: 3,
                        py: 1,
                        fontSize: "medium",
                        "&:hover": {
                            borderColor: " #64748b",
                            backgroundColor: " #475569",
                        },
                    }}
                >
                    Sign in
                </Button>
            </Box>

            <Container
                maxWidth="md"
                sx={{
                    flex: 1,
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "center",
                    alignItems: "center",
                    px: 3,
                }}
            >
                <Box
                    component="img"
                    src="/assets/images/name.png"
                    sx={() => ({
                        width: { xs: '110px', sm: "150px" },
                        height: { xs: '30px', sm: '40px' },
                        m: 'auto',
                        mt: 0,
                        mb: 0,
                    })}
                />

                <Typography
                    variant="inherit"
                    component="h1"
                    color="textSecondary"
                    sx={{
                        mb: 8,
                        textAlign: "center",
                    }}
                >
                    Transforming how we learn, think...
                </Typography>
                <AskInput isExpanded={true} />
            </Container>

            <Box
                sx={{
                    textAlign: "center",
                    pb: 4,
                    px: 3,
                }}
            >
                <Typography
                    variant="body2"
                    sx={{
                        color: "#64748b",
                        fontSize: "0.875rem",
                        display: "flex",
                        gap: 1.5,
                        width: "fit-content",
                        m: "auto",
                        mb: 0
                    }}
                >
                    <Box
                        component="span"
                        sx={{
                            textDecoration: "underline",
                            cursor: "pointer",
                            "&:hover": { color: "#94a3b8" },
                        }}
                    >
                        Terms
                    </Box>

                    <Box
                        component="span"
                        sx={{
                            textDecoration: "underline",
                            cursor: "pointer",
                            "&:hover": { color: "#94a3b8" },
                        }}
                    >
                        Privacy
                    </Box>
                </Typography>
            </Box>
        </Box>
    )
}
