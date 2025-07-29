from google import genai
from google.genai.types import HttpOptions

# from .config import GOOGLE_AI_API_KEY

GOOGLE_AI_API_KEY = "REVOKED_GOOGLE_API_KEY"

client = genai.Client(
    api_key=GOOGLE_AI_API_KEY, http_options=HttpOptions(api_version="v1")
)


def clean_book_json_data(json):
    prompt = ""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="How does AI work ?",
    )

    print(response.text)

    return response.text
