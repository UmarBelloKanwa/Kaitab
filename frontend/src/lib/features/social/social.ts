import { api } from "@/lib/api";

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


export const publishBook = (data: FormData) => {
    const formData = new FormData();

    // Append text fields
    formData.append("book_name", data.name);
    formData.append("author", data.author);
    formData.append("description", data.description);
    formData.append("slug", data.slug);
    formData.append("topics", JSON.stringify(data.topics));

    // Append file fields (check for null)
    if (data.pdfFile) formData.append("file", data.pdfFile);
    if (data.coverPhoto) formData.append("cover_photo", data.coverPhoto);
    if (data.mainPhoto) formData.append("main_photo", data.mainPhoto);

    return api.post("book/publish-book", formData, {
        headers: {
            "Content-Type": "multipart/form-data",
        },
        timeout: 0, // disable timeout
    });
};
