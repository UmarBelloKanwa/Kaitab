"use client";

import React, { useState } from "react";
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
import { publishBook } from "@/lib/features/social/social";
import Alert from "@components/auth/ErrAlert";
import AddBookTopic from "@components/social/AddBookTopic";

interface SelectedTopic {
    name: string;
    topicId: string | null;       // null if custom
    category: string;
    categoryId: string | null;    // null if custom
    isCustom: boolean;
}

interface FormData {
    mainPhoto: File | null;
    coverPhoto: File | null;
    pdfFile: File | null;
    author: string;
    name: string;
    slug: string;
    topics: SelectedTopic[];
    description: string;
}

const RESERVED_SLUGS = [
    "auth", "public", "admin", "api", "log-in", "sign-up",
    "reset-password", "publish", "profile", "settings",
    "dashboard", "user-info", "user-topics", '/', '/about', '/contact-us', '/privacy-policy',
    '/terms-of-service',
];

export default function PublishBook() {
    const [formData, setFormData] = useState<FormData>({
        mainPhoto: null as File | null,
        coverPhoto: null as File | null,
        pdfFile: null as File | null,
        author: "",
        name: "",
        slug: "",
        topics: [],
        description: "",
    });

    const [errors, setErrors] = useState({
        pdfFile: "",
        author: "",
        name: "",
        topics: "",
        slug: "",
        description: "",
        general: "",
    });

    const [coverPreview, setCoverPreview] = useState<string | null>(null);
    const [mainPreview, setMainPreview] = useState<string | null>(null);
    const [isSubmitting, setIsSubmitting] = useState(false);

    const createBook = (e: React.MouseEvent<HTMLButtonElement>) => {
        e.preventDefault();
        if (!isFormValid()) { return }

        setIsSubmitting(true);

        publishBook(formData)
            .then(() => {
                setErrors({
                    pdfFile: "",
                    author: "",
                    name: "",
                    slug: "",
                    topics: "",
                    description: "",
                    general: "",
                });
                // Success: redirect or clear form here
            })
            .catch((err) => {
                const imageErrors: string[] = [];

                if (err.main_photo) imageErrors.push(`Main photo: ${err.main_photo}`);
                if (err.cover_photo) imageErrors.push(`Cover photo: ${err.cover_photo}`);

                const newErrors = {
                    pdfFile: err.file || "",
                    author: err.author || "",
                    name: err.book_name || "",
                    topics: err.topics || "",
                    slug: err.slug || "",
                    description: err.description || "",
                    general:
                        imageErrors.length > 0
                            ? imageErrors.join(", ")
                            : err.message || err.general,
                };
                setErrors(newErrors);
                console.log(err);
            })
            .finally(() => setIsSubmitting(false));
    };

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
    const isFormValid = () => {
        return (
            formData.name.trim() !== "" &&
            formData.slug !== null &&
            formData.author.trim() !== "" &&
            formData.description.trim() !== "" &&
            formData.topics.length > 0 &&
            formData.coverPhoto !== null &&
            formData.mainPhoto !== null &&
            formData.pdfFile !== null
            // Object.values(errors).every((val) => val === "")
        );
    };

    const handleInputChange = (field: keyof typeof formData) => (
        event: React.ChangeEvent<HTMLInputElement>
    ) => {
        if (field === "slug") {
            const value = event.target.value;
            const slugRegex = /^[a-zA-Z0-9._]+$/;

            if (value.length < 5 || value.length > 50) {
                setErrors(prev => ({ ...prev, slug: "Slug must be 5–50 characters long." }));
            } else if (!slugRegex.test(value)) {
                setErrors(prev => ({ ...prev, slug: "Only letters, numbers, dots, and underscores are allowed." }));
            } else if (RESERVED_SLUGS.includes(value.toLowerCase())) {
                setErrors(prev => ({ ...prev, slug: `"${value}" is reserved and cannot be used.` }));
            } else {
                setErrors(prev => ({ ...prev, slug: "" }));
            }
        }
        setFormData((prev) => ({
            ...prev,
            [field]: event.target.value,
        }));
    };

    const [origin, setOrigin] = useState<string>("here.com");
    React.useEffect(() => {
        if (typeof window !== "undefined") {
            setOrigin(window.location.origin);
        }
    }, []);
    return (
        <Container>
            <h1>Publish Book</h1>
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
                    <FileUpload setPdfFile={(e: { target: { value: File } }) => {
                        handleInputChange("pdfFile")({
                            target: { value: e.target.value } as React.ChangeEvent<HTMLInputElement>,
                        } as React.ChangeEvent<HTMLInputElement>);
                    }} />
                    {errors.pdfFile && (
                        <Typography variant="caption" color="error">
                            {errors.pdfFile}
                        </Typography>
                    )}
                </Box>

                {/* Title Name Input */}
                <Box sx={{ mb: 1 }}>
                    <Typography variant="body2" sx={{ color: "text.secondary", mb: 1 }}>
                        Name
                    </Typography>
                    <TextField
                        fullWidth
                        value={formData.name}
                        placeholder="Book name"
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
                        Book URL name
                    </Typography>
                    <TextField
                        fullWidth
                        placeholder="Book name"
                        value={formData.slug}
                        onChange={handleInputChange("slug")}
                        helperText={errors.slug || `Create a unique name so people can easily find your Book at ${origin}/yourbook.`}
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
            </Box>
        </Container>
    );
}
