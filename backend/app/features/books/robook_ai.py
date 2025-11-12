from .schemas import book_response_schema
from app.core.config import GOOGLE_AI_API_KEY
from google import genai
from google.genai import types
import pymupdf4llm, uuid, concurrent.futures, json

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

    # prompt = (
    #     "You are to organize this extracted book data into structured JSON according to the schema below.\n\n"
    #     "Rules:\n"
    #     "- For 'type': 'text', include the full text content in 'text'.\n"
    #     "- For 'type': 'table', include a 'rows' array (each inner array = one row of strings).\n"
    #     "- For 'type': 'list', include an 'items' array (each item = one list entry).\n"
    #     "- For 'type': 'image', include 'src' (path or URL) and 'alt' (short description).\n"
    #     "- Always include the 'style' object with visual attributes like width, height, color, fontSize, fontWeight.\n"
    #     "- Preserve all extracted visual and structural information faithfully.\n\n"
    #     "Now here is the extracted book content:\n\n"
    #     f"{json.dumps(chunk_data, separators=(',', ':'), indent=2)}"
    # )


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

def validate_elements(book_json: dict):
    """
    Ensure that each element has the required fields for its type.
    Raises AssertionError if any element is missing required fields.
    """
    for chapter in book_json.get("chapters", []):
        for section in chapter.get("sections", []):
            for el in section.get("elements", []):
                el_type = el.get("type")
                if el_type == "text":
                    assert "text" in el and "contentRole" in el, f"Missing text/contentRole in {el}"
                elif el_type == "table":
                    assert "rows" in el, f"Missing rows in {el}"
                elif el_type == "list":
                    assert "items" in el, f"Missing items in {el}"
                elif el_type == "image":
                    assert "src" in el and "alt" in el, f"Missing src/alt in {el}"


def process_chunk(idx, markdown_chunk, section_id, chapter_num):
    print(f"📘 Processing Chapter {chapter_num} (section_id: {section_id})...")

    # Send to Gemini
    structured_json = clean_book_json_data(markdown_chunk)

    if not structured_json:
        print(f"❌ Skipping chunk {idx + 1} due to empty response.")
        return None
    
    # Validate element-specific fields here
    try:
        validate_elements(structured_json)
    except AssertionError as e:
        print(f"❌ Validation error in chunk {idx + 1}: {e}")
        return structured_json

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

    if not parts:
        # Log or handle empty parts safely
        return {
            "metadata": {},
            "chapters": [],
        }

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
