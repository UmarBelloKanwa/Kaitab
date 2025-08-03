GOOGLE_AI_API_KEY = "REVOKED_GOOGLE_API_KEY"

import pathlib
import json
from google import genai
from google.genai import types
import pymupdf4llm
import uuid

# from .schemas import StructuredBook
# from .config import GOOGLE_AI_API_KEY


# Initialize the Google GenAI client
client = genai.Client(api_key=GOOGLE_AI_API_KEY)

book_response_schema = {
    "required": [
        "metadata",
        "chapters",
    ],
    "properties": {
        "metadata": {
            "type": "OBJECT",
            "properties": {
                "title": {"type": "STRING"},
                "language": {"type": "STRING"},
                "totalChapters": {"type": "INTEGER"},
                "totalPages": {"type": "INTEGER"},
                "version": {"type": "STRING"},
            },
            "required": [
                "title",
                "language",
                "totalChapters",
                "totalPages",
                "version",
            ],
        },
        "chapters": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "INTEGER"},
                    "title": {"type": "STRING"},
                    "pageNumber": {"type": "INTEGER"},
                    "pagesCount": {"type": "INTEGER"},
                    "sections": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "id": {"type": "STRING"},
                                "title": {"type": "STRING"},
                                "elements": {
                                    "type": "ARRAY",
                                    "items": {
                                        "type": "OBJECT",
                                        "properties": {
                                            "type": {
                                                "type": "STRING",
                                                "enum": [
                                                    "head",
                                                    "text",
                                                    "table",
                                                    "list",
                                                    "image",
                                                ],
                                            },
                                            "text": {"type": "STRING"},
                                            "contentRole": {
                                                "type": "STRING",
                                                "enum": [
                                                    "paragraph",
                                                    "aside",
                                                    "figure",
                                                    "footnote",
                                                    "h1",
                                                    "h2",
                                                    "h3",
                                                    "h4",
                                                    "h5",
                                                    "h6",
                                                    "list",
                                                    "section",
                                                ],
                                            },
                                            "rows": {
                                                "type": "ARRAY",
                                                "items": {
                                                    "type": "ARRAY",
                                                    "items": {"type": "STRING"},
                                                },
                                            },
                                            "items": {
                                                "type": "ARRAY",
                                                "items": {"type": "STRING"},
                                            },
                                            "src": {"type": "STRING"},
                                            "alt": {"type": "STRING"},
                                            "style": {
                                                "type": "OBJECT",
                                                "properties": {
                                                    "width": {"type": "STRING"},
                                                    "height": {"type": "STRING"},
                                                    "color": {"type": "STRING"},
                                                    "fontSize": {"type": "STRING"},
                                                    "fontWeight": {"type": "STRING"},
                                                    "fontStyle": {"type": "STRING"},
                                                    "textDecoration": {
                                                        "type": "STRING"
                                                    },
                                                    "textAlign": {"type": "STRING"},
                                                    "lineHeight": {"type": "STRING"},
                                                    "margin": {"type": "STRING"},
                                                    "padding": {"type": "STRING"},
                                                    "border": {"type": "STRING"},
                                                    "display": {"type": "STRING"},
                                                    "position": {"type": "STRING"},
                                                    "top": {"type": "STRING"},
                                                    "left": {"type": "STRING"},
                                                    "right": {"type": "STRING"},
                                                    "bottom": {"type": "STRING"},
                                                    "zIndex": {"type": "NUMBER"},
                                                },
                                            },
                                        },
                                        "required": ["type", "contentRole", "style"],
                                    },
                                },
                            },
                            "required": ["id", "title", "elements"],
                        },
                    },
                },
                "required": [
                    "id",
                    "title",
                    "pageNumber",
                    "pagesCount",
                    "sections",
                ],
            },
        },
    },
    "type": "OBJECT",
}


def clean_book_json_data(chunk_data):
    # Sends book Markdown content to Google GenAI and returns a structured JSON response.
    prompt = (
        "The following is structured information extracted from a PDF file, including per-page metadata, text, tables, and images. "
        "Please analyze it and return a structured JSON representing the book content in the format provided below.\n\n"
        "Special instructions:\n"
        "- For each image:\n"
        "  - Convert `bbox` (bounding box) to a CSS-style `style` dictionary:\n"
        "    - `left` = bbox[0] → style.left (in px)\n"
        "    - `top` = bbox[1] → style.top (in px)\n"
        "    - `width` = bbox[2] - bbox[0] → style.width (in px)\n"
        "    - `height` = bbox[3] - bbox[1] → style.height (in px)\n"
        '    - Set style.position = "absolute"\n'
        '  - Set `type` = "image"\n'
        '  - Set `contentRole` = "figure"\n'
        '  - Set `alt` = "Extracted image from page {page_number}"\n'
        '  - Set `src` = "images/page_{page_number}_Picture_{image_number}.png"\n\n'
        "Organize the following book content into a structured JSON:\n\n"
        "Now here is the extracted book content:\n\n"
        f"{json.dumps(chunk_data, indent=2)}\n"
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=book_response_schema,
        ),
    )

    try:
        return response.text
    except Exception as e:
        print(f"Error parsing response: {e}")
        return None


def process_book_markdown(file_path):
    # Extract Markdown content from the PDF
    document = pymupdf4llm.to_markdown(
        doc=file_path,
        write_images=True,
        page_chunks=True,  # Output is list of dicts with 'markdown' key
        image_path="images",
        image_format="png",
        dpi=300,
        force_text=True,
    )

    # Generate overlapping chunks
    markdown_chunks = sliding_markdown_chunks(document, window_size=3, stride=2)

    partial_jsons = []

    for idx, (markdown_chunk, section_id, chapter_num) in enumerate(markdown_chunks):
        print(f"📘 Processing Chapter {chapter_num} (section_id: {section_id})...")

        # Send to Gemini
        structured_json = clean_book_json_data(markdown_chunk)

        if not structured_json:
            print(f"❌ Skipping chunk {idx + 1} due to empty response.")
            continue

        # Store the parsed JSON object in memory
        try:
            parsed = json.loads(structured_json)
            partial_jsons.append(parsed)
        except Exception as e:
            print(f"⚠️ Failed to parse JSON for chunk {idx + 1}: {e}")
            continue

        # 🧩 Merge all structured chunks into a final book object
        print("🔗 Merging structured JSON parts...")

    merged_book = merge_structured_parts(partial_jsons)

    # 💾 Save the final merged structured JSON
    final_output_path = "final_structured_book.json"
    pathlib.Path(final_output_path).write_text(
        json.dumps(merged_book, indent=2), encoding="utf-8"
    )
    print(f"📘 Final structured book saved to: {final_output_path}")


def sliding_markdown_chunks(
    llama_docs,
    window_size=3,
    stride=2,
    char_limit=25000,  # character-based approximation for token limits
):
    chunks = []
    total_pages = len(llama_docs)

    for i in range(0, total_pages, stride):
        window_docs = llama_docs[i : i + window_size]
        if not window_docs:
            continue

        # Combine window content
        combined = window_docs

        # Cut if too long
        if len(combined) > char_limit:
            combined = combined[:char_limit].rsplit("\n", 1)[0]  # avoid mid-line cut

        # Estimate chapter number from first doc
        chapter_number = (i // window_size) + 1

        # Add heading and section ID
        section_id = str(uuid.uuid4())
        markdown_chunk = f"# Chapter {chapter_number}\n\n<!-- section_id: {section_id} -->\n\n{combined}"
        chunks.append((markdown_chunk, section_id, chapter_number))

        if i + window_size >= total_pages:
            break

    return chunks


def merge_structured_parts(parts):
    final_chapters = []
    section_counter = 1
    element_counter = 1
    chapter_counter = 1

    for part in parts:
        part_chapters = part.get("chapters", [])

        for chapter in part_chapters:
            chapter["id"] = chapter_counter
            chapter_counter += 1

            for section in chapter.get("sections", []):
                section["id"] = f"sec-{section_counter}"
                section_counter += 1

                for element in section.get("elements", []):
                    element["id"] = element_counter
                    element_counter += 1

            final_chapters.append(chapter)

    metadata = parts[0].get("metadata", {})
    metadata["totalChapters"] = len(final_chapters)
    metadata["totalPages"] = sum(c.get("pagesCount", 1) for c in final_chapters)

    return {"metadata": metadata, "chapters": final_chapters}


# Example usage
markdown_file = "adob.pdf"  # Replace with the path to your PDF file
process_book_markdown(markdown_file)
