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
                                            "text": {
                                                "type": "STRING",
                                                "minLength": 1,  # forces non-empty strings
                                            },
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
                                                "required": [
                                                    "width",
                                                    "height",
                                                    "color",
                                                    "fontSize",
                                                    "fontWeight",
                                                    "fontStyle",
                                                    "textDecoration",
                                                    "textAlign",
                                                    "lineHeight",
                                                    "margin",
                                                    "padding",
                                                    "border",
                                                    "display",
                                                    "position",
                                                    "top",
                                                    "left",
                                                    "right",
                                                    "bottom",
                                                    "zIndex",
                                                ],
                                            },
                                        },
                                        "required": [
                                            "type",
                                            "contentRole",
                                            "style",
                                            "text",
                                        ],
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

GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY", "")

# from .schemas import book_response_schema
# from .config import GOOGLE_AI_API_KEY
from google import genai
from google.genai import types
import os, pymupdf4llm, uuid, concurrent.futures, json

# Initialize the Google GenAI client
client = genai.Client(api_key=GOOGLE_AI_API_KEY)


def clean_book_json_data(chunk_data):
    # Sends book Markdown content to Google GenAI and returns a structured JSON response.

    prompt = (
        "The following is structured information extracted from a PDF book file, including per-page metadata, text, tables, and images. "
        "Each element includes its own style properties.\n\n"
        "Please analyze this content and organize it into a well-structured JSON format representing the book's content. "
        "For any element with 'type': 'text', ALWAYS include the complete textual content in the 'text' property — never leave it empty or omit it.\n"
        "Tables, lists, and images as separate element types with their respective properties intact.\n"
        "Make sure to preserve the style properties for all text, tables, and images.\n\n"
        "Here is the extracted book content:\n\n"
        f"{json.dumps(chunk_data, separators=(',', ':'), indent=2)}\n"
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=types.Schema(**book_response_schema),
        ),
    )

    try:
        if not response.text:
            print(f"⚠️ Gemini JSON parse error: No respone.text")
            return None

        return json.loads(response.text)
    except Exception as e:
        print(f"⚠️ Gemini JSON parse error: {e}")
        return None


def process_chunk(idx, markdown_chunk, section_id, chapter_num):
    print(f"📘 Processing Chapter {chapter_num} (section_id: {section_id})...")

    # Send to Gemini
    structured_json = clean_book_json_data(markdown_chunk)

    if not structured_json:
        print(f"❌ Skipping chunk {idx + 1} due to empty response.")
        return None

    return structured_json


def normalize_for_json(obj):
    """Recursively convert PyMuPDF Rects and other non-serializable objects to JSON-safe values."""
    if isinstance(obj, dict):
        return {k: normalize_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [normalize_for_json(v) for v in obj]
    elif hasattr(obj, "is_rect") or obj.__class__.__name__ == "Rect":
        # Convert Rect to list of floats
        return [float(obj.x0), float(obj.y0), float(obj.x1), float(obj.y1)]
    else:
        return obj


def book_to_json(file_path, tmp_dir):
    # Extract Markdown content from the PDF
    document = pymupdf4llm.to_markdown(
        doc=file_path,
        write_images=True,
        page_chunks=True,  # Output is list of dicts with 'markdown' key
        image_path=tmp_dir,
        image_format="png",
        dpi=300,
        force_text=True,
    )

    # Add CSS-like style to each image/table using bbox
    for page in document:
        if isinstance(page, dict):
            for image in page.get("images", []):
                if "bbox" in image:
                    image.update(
                        bbox_to_style(image["bbox"])
                    )  # <== This unpacks style keys directly into image
            for table in page.get("tables", []):
                if "bbox" in table:
                    table.update(bbox_to_style(table["bbox"]))

    document = normalize_for_json(document)

    # Generate overlapping chunks
    markdown_chunks = sliding_markdown_chunks(document, char_limit=25000, overlap=1)

    partial_jsons = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=7) as executor:
        # Submit all tasks
        futures = [
            executor.submit(process_chunk, idx, markdown_chunk, section_id, chapter_num)
            for idx, (markdown_chunk, section_id, chapter_num) in enumerate(
                markdown_chunks
            )
        ]

        # Process completed futures as they finish
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result is not None:
                partial_jsons.append(result)

    # Merge all structured chunks into a final book object
    print("🔗 Merging structured JSON parts...")
    merged_book = merge_structured_parts(partial_jsons)

    return merged_book


def sliding_markdown_chunks(pages, char_limit=25000, overlap=2):
    chunks = []
    current = []
    current_size = 0
    chapter_num = 1

    for page in pages:
        page_str = json.dumps(page, separators=(",", ":"))
        page_size = len(page_str)

        # Start new chunk if adding this page would exceed limit
        if current and current_size + page_size > char_limit:
            section_id = str(uuid.uuid4())
            chunks.append(
                (
                    f"# Chapter {chapter_num}\n<!-- section_id: {section_id} -->\n{json.dumps(current, separators=(',', ':'))}",
                    section_id,
                    chapter_num,
                )
            )
            chapter_num += 1
            current = current[-overlap:]  # keep overlap pages
            current_size = sum(
                len(json.dumps(p, separators=(",", ":"))) for p in current
            )

        current.append(page)
        current_size += page_size

    # Last chunk
    if current:
        section_id = str(uuid.uuid4())
        chunks.append(
            (
                json.dumps(current, separators=(",", ":")),
                section_id,
                chapter_num,
            )
        )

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


def bbox_to_style(bbox):
    left = bbox[0]
    top = bbox[1]
    right = bbox[2]
    bottom = bbox[3]
    width = right - left
    height = bottom - top

    return {
        "position": "absolute",
        "left": f"{left:.2f}px",
        "top": f"{top:.2f}px",
        "right": f"{right:.2f}px",
        "bottom": f"{bottom:.2f}px",
        "width": f"{width:.2f}px",
        "height": f"{height:.2f}px",
    }


if __name__ == "__main__":
    book_json = book_to_json("adob.pdf", "images")
    with open("final_structured_book.json", "w", encoding="utf8") as f:
        json.dump(book_json, f, ensure_ascii=False, indent=2)

# from fastapi.testclient import TestClient
# from .app import app

# client = TestClient(app=app)
