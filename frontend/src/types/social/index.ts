export interface TopicResponse {
    name: string;
    category: string;
}

export interface BookResponse {
    slug: string;
    publicId: string; // UUID as string
    author: string;
    content: Record<string, unknown>; // Assuming content is a JSON object
    fileUrl: string;
    coverPhotoUrl: string;
    mainPhotoUrl: string;
    name: string;
    topics: TopicResponse[];
    description: string | null;
    customTopics: TopicResponse[];
    uploadedAt: string; // ISO 8601 string
    updatedAt: string;
}
