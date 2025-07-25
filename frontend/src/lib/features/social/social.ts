import { api } from "@/lib/api";

export const publishBook = (data: {
    mainPhoto: File | null;
    coverPhoto: File | null;
    pdfFile: File | null;
    author: string;
    name: string;
    topic: string;
    description: string;
}) => {
    const formData = new FormData();

    // Append text fields
    formData.append("book_name", data.name);
    formData.append("author", data.author);
    formData.append("description", data.description);
    formData.append("topic", data.topic);

    // Append file fields (check for null)
    if (data.pdfFile) formData.append("file", data.pdfFile);
    if (data.coverPhoto) formData.append("cover_photo", data.coverPhoto);
    if (data.mainPhoto) formData.append("main_photo", data.mainPhoto);

    return api.post("book/publish-book", formData, {
        headers: {
            "Content-Type": "multipart/form-data",
        },
    });
};
