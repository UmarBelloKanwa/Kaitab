from google import genai
from google.genai.types import HttpOptions
from .config import GOOGLE_AI_API_KEY

client = genai.Client(
    api_key=GOOGLE_AI_API_KEY, http_options=HttpOptions(api_version="v1")
)


# def clean_book_json_data(json):
#     prompt = ""
#     response = client.models.generate_content(
#         model="gemini-2.5-flash",
#         contents="How does AI work ?",
#     )

#     print(response.text)
#     response.text

#     return {}


def clean_json(book_json: dict):

    # Get Chapters count
    chapters_count = 0
    clean_data: dict = {
        "metadata": {
            "language": book_json.get("language"),
            "totalPages": book_json.get("page_count"),
            "version": book_json.get("pdf_version"),
            "chaptersCount": chapters_count,
        },
        "chapters": [],
    }

    for element in book_json.get("elements", []):
        font_size: int = element.get("Font", {}).get("TextSize", 12)
        if font_size >= 18:
            chapters_count += 1

        chapter: dict = {"id": chapters_count, "sections": []}


        path: str = element.get("Path")
        path: str = path.lower()
        

        chapter["sections"]
        clean_data["chapters"].append(chapter)

    # Add the total chapters
    clean_data["metadata"]["chaptersCount"] = chapters_count

    return clean_data

