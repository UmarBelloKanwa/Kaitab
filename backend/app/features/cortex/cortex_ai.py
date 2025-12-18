from app.core.config import GOOGLE_AI_API_KEY
from google import genai
from google.genai import types
import json

# Initialize the Google GenAI client
client = genai.Client(api_key=GOOGLE_AI_API_KEY)


def generate_social_post(content: dict,  title: str):
    # Convert chapter_content to JSON string
    content_json = json.dumps(content, separators=(",", ":"), indent=2)

    # Prepare prompt
    prompt = (
        f"The following is structured content with the title '{title}':\n\n"
        f"{content_json}\n\n"
        "Using ONLY the information from the article’s text, ideas, and story above, "
        "write ONE engaging social media post. Focus on key insights, interesting facts, "
        "or meaningful messages from the content. "
        "Do NOT mention or describe JSON, data structures, file formats, or any technical details. "
        "Write approximately 2–3 sentences that provide real value and understanding. "
        "Make the post attention-grabbing and suitable for platforms like Twitter (as a short thread) or LinkedIn. "
        "Use clear paragraph breaks (empty lines) for readability, "
        "and return ONLY the post text in natural, plain language. don't use em dash (—)"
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
