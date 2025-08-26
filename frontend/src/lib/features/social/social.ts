import { api } from "@/lib/api";
import { UserFormData } from "@/types/social";


export const publishBook = (data: UserFormData) => {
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
        // responseType: "stream",
        // adapter: 'fetch',
        headers: {
            "Content-Type": "multipart/form-data",
        },
        timeout: 0, // disable timeout
    });
};

export const getStreamNotifications = () => {
    return api.get("notification/stream", {
        responseType: "stream",
        adapter: 'fetch',
        timeout: 0, // disable timeout
    });
};
