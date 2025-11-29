from app.core.config import GOOGLE_AI_API_KEY
from google import genai
from google.genai import types
import json

# Initialize the Google GenAI client
client = genai.Client(api_key=GOOGLE_AI_API_KEY)


def generate_social_post(chapter_content: dict, book_name: str, chapter_title: str):
    # Convert chapter_content to JSON string
    chapter_json = json.dumps(chapter_content, separators=(",", ":"), indent=2)

    # Prepare prompt
    prompt = (
        f"The following is structured content from multiple chapters of the book '{book_name}':\n\n"
        f"{chapter_json}\n\n"
        "Using ONLY the information about the chapters’ text, ideas, and story content above, "
        "create ONE engaging social media post. Focus on the insights, interesting facts, or key messages from the chapters. "
        "Do NOT describe JSON structure, file formats, or any technical details. "
        "Make it detailed enough to give readers meaningful insight, approximately 7-11 sentences. "
        "Make it attention-grabbing and suitable for platforms like Twitter (thread) or LinkedIn. "
        "Use paragraph breaks (empty lines) for readability, separate sentences clearly, "
        "and return only the post text in plain language."
    )

    # Call Gemini
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="text/plain"  # we want plain text for the social post
        ),
    )

    # Extract generated post text
    post_text = response.text  # Gemini returns structured content array

    if not post_text:
        return None

    return post_text.strip()
