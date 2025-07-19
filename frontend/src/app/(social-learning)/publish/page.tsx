"use client";

import React, { useState } from "react";
import {
    Typography,
    Container,
    Box,
    Button,
    TextField,
    IconButton,
} from "@mui/material";
import CameraAlt from "@mui/icons-material/CameraAlt";
import FileUpload from "@components/social/FileUpload";

export default function PublishBook() {
    const [formData, setFormData] = useState({
        mainPhoto: null as File | null,
        coverPhoto: null as File | null,
        pdfFile: null as File | null,
        name: "",
        description: "",
    });

    const [coverPreview, setCoverPreview] = useState<string | null>(null);
    const [mainPreview, setMainPreview] = useState<string | null>(null);
    const [isSubmitting, setIsSubmitting] = React.useState(false);

    const publishBook = (e: React.MouseEvent<HTMLButtonElement>) => {
        e.preventDefault();
    }

    const handleImageChange = (field: "coverPhoto" | "mainPhoto") => (
        e: React.ChangeEvent<HTMLInputElement>
    ) => {
        const file = e.target.files?.[0];
        if (file) {
            const previewURL = URL.createObjectURL(file);
            setFormData((prev) => ({ ...prev, [field]: file }));

            if (field === "coverPhoto") {
                setCoverPreview(previewURL);
            } else {
                setMainPreview(previewURL);
            }
        }
    };

    const handleInputChange = (field: string) => (event: React.ChangeEvent<HTMLInputElement>) => {
        setFormData((prev) => ({
            ...prev,
            [field]: event.target.value,
        }));
    };

    return (
        <Container>
            <h1> Publish Book </h1>
            <Box maxWidth="sm" sx={{ m: "auto", mb: 5, width: "100%" }}>
                {/* Cover Photo Upload */}
                <Box
                    sx={{
                        position: "relative",
                        height: 200,
                        overflow: "hidden",
                        borderRadius: 1,
                        border: "1px solid rgba(33, 19, 116, 0.3)",
                        bgcolor: "background.paper",
                        backgroundSize: "cover",
                        backgroundPosition: "center",
                        backgroundImage: `url(${coverPreview || "/cover-image.png"})`,
                        "&:hover": {
                            borderColor: "grey.400",
                        },
                    }}
                >
                    <input
                        type="file"
                        accept="image/*"
                        hidden
                        id="cover-upload"
                        onChange={handleImageChange("coverPhoto")}
                    />
                    <label htmlFor="cover-upload">
                        <IconButton
                            component="span"
                            sx={{
                                position: "absolute",
                                top: "50%",
                                left: "50%",
                                transform: "translate(-50%, -50%)",
                                bgcolor: "rgba(0,0,0,0.5)",
                                "&:hover": { bgcolor: "rgba(0,0,0,0.7)" },
                            }}
                        >
                            <CameraAlt sx={{ color: "white", fontSize: 32 }} />
                        </IconButton>
                    </label>
                </Box>

                {/* Main Photo Upload */}
                <Box
                    sx={{
                        position: "relative",
                        mt: -3,
                        ml: 3,
                        mb: 3,
                        width: 110,
                        height: 100,
                        border: "1px solid rgba(33, 19, 116, 0.3)",
                        bgcolor: "background.paper",
                        borderRadius: 2,
                        backgroundSize: "cover",
                        backgroundPosition: "center",
                        backgroundImage: `url(${mainPreview || "/cover-image.png"})`,
                        "&:hover": {
                            borderColor: "grey.400",
                        },
                    }}
                >
                    <input
                        type="file"
                        accept="image/*"
                        hidden
                        id="main-upload"
                        onChange={handleImageChange("mainPhoto")}
                    />
                    <label htmlFor="main-upload">
                        <IconButton
                            component="span"
                            sx={{
                                position: "absolute",
                                top: "50%",
                                left: "50%",
                                transform: "translate(-50%, -50%)",
                                bgcolor: "rgba(0,0,0,0.5)",
                                "&:hover": { bgcolor: "rgba(0,0,0,0.7)" },
                            }}
                        >
                            <CameraAlt sx={{ color: "white", fontSize: 28 }} />
                        </IconButton>
                    </label>
                </Box>

                {/* Book Upload */}
                <Box sx={{ mb: 1.5 }}>
                    <Typography
                        variant="body2"
                        component="div"
                        align="left"
                        sx={{ color: "text.secondary", mb: 1 }}
                    >
                        Upload book
                    </Typography>
                    <FileUpload setPdfFile={handleInputChange("pdfFile")} />
                </Box>

                {/* Form Fields */}
                <Box sx={{ mb: 1 }}>
                    <Typography
                        variant="body2"
                        sx={{ color: "text.secondary", mb: 1 }}
                    >
                        Name
                    </Typography>
                    <TextField
                        fullWidth
                        variant="outlined"
                        value={formData.name}
                        placeholder="Book name"
                        onChange={handleInputChange("name")}
                        sx={{ mb: 2 }}
                    />
                </Box>

                <Box sx={{ mb: 1 }}>
                    <Typography
                        variant="body2"
                        sx={{ color: "text.secondary", mb: 1 }}
                    >
                        Description
                    </Typography>
                    <TextField
                        fullWidth
                        multiline
                        rows={5}
                        variant="outlined"
                        placeholder="Book description"
                        value={formData.description}
                        onChange={handleInputChange("description")}
                        sx={{ mb: 2 }}
                    />
                </Box>

                <Box sx={{ width: "50%", m: "auto" }}>
                    <Button
                        type="submit"
                        variant="outlined"
                        fullWidth
                        color="secondary"
                        loading={isSubmitting}
                        loadingPosition="end"
                        onClick={publishBook}
                        sx={{ borderRadius: 2 }}
                    >
                        Publish
                    </Button>
                </Box>
            </Box>
        </Container>
    );
}
