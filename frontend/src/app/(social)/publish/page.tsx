"use client";

import React from "react";
import {
    Typography,
    Container,
    Box,
    Button,
    IconButton,
    TextField,
} from "@mui/material";
import CameraAlt from "@mui/icons-material/CameraAlt";
import FileUpload from "@components/social/FileUpload";
import Alert from "@components/auth/ErrAlert";
import AddBookTopic from "@components/social/AddBookTopic";
import usePublishPage from "@hooks/social/usePublishBook";
import { SelectedTopic } from "@/types/social";
import ProcessingToast from "@components/social/BookOnProcessToast";


export default function PublishBook() {
    const {
        coverPreview, handleImageChange,
        mainPreview, errors, setPdf,
        handleInputChange, formData,
        setFormData, isFormValid,
        isSubmitting, createBook, origin,
        showToast, closeToast
    } = usePublishPage();

    return (
        <Container>
            <h1 style={{ marginBottom: 1 }}> Upload Book </h1>
            <Box maxWidth="sm" sx={{
                m: "auto", mb: 5, width: "100%",
                position: "relative",
                top: 0,
                height: "100%",
                overflow: "hidden",
            }}>
                <Typography>
                    Transform your book into a Robook - an intelligent book that understands, interacts, and solves problems.
                </Typography> <br />

                {/* Cover Photo Upload */}
                <Box
                    sx={{
                        position: "relative",
                        height: 200,
                        overflow: "hidden",
                        borderRadius: 1,
                        border: "1px solid rgba(33, 19, 116, 0.3)",
                        bgcolor: "background.paper",
                        backgroundSize: "100% 100%",
                        backgroundPosition: "center",
                        backgroundRepeat: "no-repeat",
                        backgroundImage: `url(${coverPreview || "/cover-image.png"})`,
                        "&:hover": {
                            borderColor: "rgba(33, 19, 116, 0.7)",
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
                        backgroundSize: "100% 100%",
                        backgroundPosition: "center",
                        backgroundImage: `url(${mainPreview || "/cover-image.png"})`,
                        "&:hover": {
                            borderColor: "rgba(33, 19, 116, 0.7)",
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

                {/* PDF Upload */}
                <Box sx={{ mb: 1.5 }}>
                    <Typography
                        variant="body2"
                        component="div"
                        align="left"
                        sx={{ color: "text.secondary", mb: 1 }}
                    >
                        Upload book
                    </Typography>
                    <FileUpload setPdfFile={setPdf} />
                    {errors.pdfFile && (
                        <Typography variant="caption" color="error">
                            {errors.pdfFile}
                        </Typography>
                    )}
                </Box>

                {/* Title Name Input */}
                <Box sx={{ mb: 1 }}>
                    <Typography variant="body2" sx={{ color: "text.secondary", mb: 1 }}>
                        Book name
                    </Typography>
                    <TextField
                        fullWidth
                        value={formData.name}
                        placeholder="Robook name"
                        onChange={handleInputChange("name")}
                        helperText={errors.name || "Enter the name of the book"}
                        error={Boolean(errors.name)}
                        sx={{ mb: 2 }}
                    />
                </Box>

                {/* Author Input */}
                <Box sx={{ mb: 1 }}>
                    <Typography variant="body2" sx={{ color: "text.secondary", mb: 1 }}>
                        Author
                    </Typography>
                    <TextField
                        fullWidth
                        value={formData.author}
                        placeholder="Author name"
                        onChange={handleInputChange("author")}
                        helperText={errors.author || "Enter the author’s name"}
                        error={Boolean(errors.author)}
                        sx={{ mb: 2 }}
                    />
                </Box>
                <Box sx={{ mb: 1 }}>
                    <Typography variant="body2" sx={{ color: "text.secondary", mb: 1 }}>
                        Topic
                    </Typography>
                    <AddBookTopic
                        onChange={(selectedTopics: SelectedTopic[]) => {
                            setFormData((prev) => ({
                                ...prev,
                                topics: selectedTopics
                            }));
                        }}
                    />
                </Box>
                {/* Page name Input */}
                <Box sx={{ mb: 1, mt: 3 }}>
                    <Typography variant="body2" sx={{ color: "text.secondary", mb: 1 }}>
                        Book URL name (Robook)
                    </Typography>
                    <TextField
                        fullWidth
                        placeholder="Book name"
                        value={formData.slug}
                        onChange={handleInputChange("slug")}
                        helperText={errors.slug || `Create a unique name so people can easily find your Robook at ${origin}/yourbook.`}
                        error={Boolean(errors.slug)}
                        sx={{ mb: 2 }}
                    />
                </Box>

                {/* Description Input */}
                <Box sx={{ mb: 1 }}>
                    <Typography variant="body2" sx={{ color: "text.secondary", mb: 1 }}>
                        Description
                    </Typography>
                    <TextField
                        fullWidth
                        multiline
                        rows={5}
                        placeholder="Book description"
                        value={formData.description}
                        onChange={handleInputChange("description")}
                        helperText={
                            errors.description || "Write a short description of the book"
                        }
                        error={Boolean(errors.description)}
                        sx={{ mb: 2 }}
                    />
                </Box>

                {errors.general && (
                    <Alert severity="error" sx={{ mb: 2 }}>
                        {errors.general}
                    </Alert>
                )}

                <Box sx={{ width: "50%", m: "auto" }}>
                    <Button
                        type="submit"
                        variant="outlined"
                        fullWidth
                        color="secondary"
                        disabled={!isFormValid()}
                        loading={isSubmitting}
                        loadingPosition="end"
                        onClick={createBook}
                        sx={{ borderRadius: 2 }}
                    >
                        {isSubmitting ? "Publishing..." : "Publish"}
                    </Button>
                </Box>
                <ProcessingToast
                    isVisible={showToast}
                    onClose={closeToast}
                    title={formData.name}
                    author={formData.author}
                    description={formData.description}
                    fileName={formData.pdfFile?.name}
                    estimatedTime="2-3 minutes"
                    slug={`${origin}/${formData.slug}`}
                />
            </Box>
        </ Container>
    );
}
