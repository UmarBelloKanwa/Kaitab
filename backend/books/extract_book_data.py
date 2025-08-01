from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from unstructured.partition.pdf import partition_pdf
import shutil
import os
import tempfile
import logging
from typing import List, Dict, Any, Optional
import re
from collections import defaultdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="PDF Book Structure Extraction API",
    description="Extract structured book data from PDF files",
    version="1.0.0",
)

# File size limit (10MB)
MAX_FILE_SIZE = 10 * 1024 * 1024


@app.get("/")
def read_root():
    return {"message": "PDF Book Structure Extraction API is running!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


def validate_pdf_file(file: UploadFile) -> None:
    """Validate uploaded file"""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    if file.size and file.size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE/1024/1024}MB",
        )


def detect_chapter_title(text: str) -> Optional[str]:
    """Detect if text is a chapter title"""
    chapter_patterns = [
        r"^Chapter\s+\d+:?\s*(.+)$",
        r"^Ch\.\s*\d+:?\s*(.+)$",
        r"^\d+\.\s+(.+)$",
        r"^Part\s+\d+:?\s*(.+)$",
        r"^Section\s+\d+:?\s*(.+)$",
    ]

    for pattern in chapter_patterns:
        match = re.match(pattern, text.strip(), re.IGNORECASE)
        if match:
            return text.strip()

    # If text is short and in title case, might be a chapter
    if len(text.strip()) < 100 and text.strip().istitle():
        return text.strip()

    return None


def detect_section_title(text: str) -> Optional[str]:
    """Detect if text is a section title"""
    if len(text.strip()) < 100 and (text.strip().istitle() or text.strip().isupper()):
        return text.strip()
    return None


def extract_style_info(element) -> Dict[str, Any]:
    """Extract style information from element metadata"""
    style = {
        "fontSize": 12,
        "fontFamily": "Arial",
        "fontWeight": "normal",
        "color": "#000000",
    }

    # Try to extract font info from metadata if available
    if hasattr(element, "metadata") and element.metadata:
        metadata = element.metadata
        # Add any available style information
        if hasattr(metadata, "text_as_html") and metadata.text_as_html:
            # Parse basic HTML tags for style
            if "<b>" in str(metadata.text_as_html) or "<strong>" in str(
                metadata.text_as_html
            ):
                style["fontWeight"] = "bold"
            if "<i>" in str(metadata.text_as_html) or "<em>" in str(
                metadata.text_as_html
            ):
                style["fontStyle"] = "italic"
            if "<u>" in str(metadata.text_as_html):
                style["textDecoration"] = "underline"

    return style


def create_table_element(element, element_id: int) -> Dict[str, Any]:
    """Create table element from unstructured table data"""
    table_data = {
        "id": element_id,
        "type": "table",
        "contentRole": "data",
        "headers": [],
        "rows": [],
        "style": {"border": "1px solid #000", "cellPadding": 5, "cellSpacing": 0},
    }

    # Try to parse table structure if available
    if hasattr(element, "metadata") and element.metadata:
        # This is a simplified approach - you might need to enhance based on your PDF structure
        text_lines = element.text.strip().split("\n")
        if len(text_lines) > 1:
            table_data["headers"] = [
                col.strip() for col in text_lines[0].split("\t") if col.strip()
            ]
            for line in text_lines[1:]:
                row = [col.strip() for col in line.split("\t") if col.strip()]
                if row:
                    table_data["rows"].append(row)

    return table_data


def create_list_element(element, element_id: int) -> Dict[str, Any]:
    """Create list element from unstructured list data"""
    items = []
    text_lines = element.text.strip().split("\n")

    for line in text_lines:
        line = line.strip()
        if line and (
            line.startswith("•")
            or line.startswith("-")
            or line.startswith("*")
            or re.match(r"^\d+\.", line)
        ):
            # Remove list markers
            clean_line = re.sub(r"^[•\-\*]\s*|^\d+\.\s*", "", line)
            items.append(clean_line)
        elif line:
            items.append(line)

    return {
        "id": element_id,
        "type": "list",
        "contentRole": "data",
        "items": items,
        "style": extract_style_info(element),
    }


def structure_pdf_content(elements) -> Dict[str, Any]:
    """Structure PDF elements into book format"""

    # Initialize book structure
    book_data = {
        "metadata": {
            "title": "Extracted PDF Document",
            "language": "en-US",
            "totalChapters": 0,
            "totalPages": 0,
            "version": "1.0",
        },
        "chapters": [],
    }

    # Group elements by page
    pages = defaultdict(list)
    max_page = 1

    for element in elements:
        if not element.text or not element.text.strip():
            continue

        page_num = 1  # Default page
        if hasattr(element, "metadata") and element.metadata:
            page_num = getattr(element.metadata, "page_number", 1)

        pages[page_num].append(element)
        max_page = max(max_page, page_num)

    book_data["metadata"]["totalPages"] = max_page

    # Process elements to create chapters and sections
    current_chapter = None
    current_section = None
    element_id_counter = 1
    chapter_id_counter = 1
    section_id_counter = 1

    # Try to extract title from first few elements
    title_found = False
    for page_num in sorted(pages.keys()):
        if title_found:
            break
        for element in pages[page_num][:3]:  # Check first 3 elements
            if element.category == "Title" and len(element.text.strip()) < 100:
                book_data["metadata"]["title"] = element.text.strip()
                title_found = True
                break

    for page_num in sorted(pages.keys()):
        for element in pages[page_num]:
            text = element.text.strip()
            if not text:
                continue

            # Check if this is a chapter title
            chapter_title = detect_chapter_title(text)
            if chapter_title and (element.category == "Title" or len(text) < 150):
                # Start new chapter
                current_chapter = {
                    "id": chapter_id_counter,
                    "title": chapter_title,
                    "pageNumber": page_num,
                    "pagesCount": 1,
                    "sections": [],
                }
                book_data["chapters"].append(current_chapter)
                chapter_id_counter += 1
                current_section = None
                continue

            # Check if this is a section title
            section_title = detect_section_title(text)
            if (
                section_title
                and element.category in ["Title", "Header"]
                and len(text) < 100
            ):
                # Start new section
                if not current_chapter:
                    # Create default chapter if none exists
                    current_chapter = {
                        "id": chapter_id_counter,
                        "title": f"Chapter {chapter_id_counter}",
                        "pageNumber": page_num,
                        "pagesCount": 1,
                        "sections": [],
                    }
                    book_data["chapters"].append(current_chapter)
                    chapter_id_counter += 1

                current_section = {
                    "id": f"sec-{section_id_counter}",
                    "title": section_title,
                    "elements": [],
                }
                current_chapter["sections"].append(current_section)
                section_id_counter += 1
                continue

            # Create content element
            if not current_chapter:
                # Create default chapter
                current_chapter = {
                    "id": chapter_id_counter,
                    "title": f"Chapter {chapter_id_counter}",
                    "pageNumber": page_num,
                    "pagesCount": 1,
                    "sections": [],
                }
                book_data["chapters"].append(current_chapter)
                chapter_id_counter += 1

            if not current_section:
                # Create default section
                current_section = {
                    "id": f"sec-{section_id_counter}",
                    "title": "Content",
                    "elements": [],
                }
                current_chapter["sections"].append(current_section)
                section_id_counter += 1

            # Create element based on type
            if element.category == "Table":
                content_element = create_table_element(element, element_id_counter)
            elif element.category in ["ListItem", "BulletedText"]:
                content_element = create_list_element(element, element_id_counter)
            else:
                # Regular text element
                content_element = {
                    "id": element_id_counter,
                    "type": "text",
                    "contentRole": "paragraph",
                    "text": text,
                    "style": extract_style_info(element),
                }

            current_section["elements"].append(content_element)
            element_id_counter += 1

    # Update chapter page counts and total chapters
    for i, chapter in enumerate(book_data["chapters"]):
        if i < len(book_data["chapters"]) - 1:
            next_chapter_page = book_data["chapters"][i + 1]["pageNumber"]
            chapter["pagesCount"] = next_chapter_page - chapter["pageNumber"]
        else:
            chapter["pagesCount"] = max_page - chapter["pageNumber"] + 1

    book_data["metadata"]["totalChapters"] = len(book_data["chapters"])

    return book_data


@app.post("/book-json")
async def extract_book_structure(book: UploadFile = File(...)):
    """Extract structured book data from uploaded PDF file"""
    temp_file_path = None

    try:
        # Validate file
        validate_pdf_file(book)

        logger.info(f"Processing PDF book: {book.filename}")

        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp:
            while chunk := await book.read(8192):
                temp.write(chunk)
            temp_file_path = temp.name

        # Check file size
        file_size = os.path.getsize(temp_file_path)
        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size: {MAX_FILE_SIZE/1024/1024}MB",
            )

        # Parse PDF with enhanced options for structure detection
        elements = partition_pdf(
            temp_file_path,
            strategy="hi_res",  # Use high resolution for better structure detection
            include_page_breaks=True,
            infer_table_structure=True,
        )

        # Structure the content
        book_structure = structure_pdf_content(elements)

        logger.info(
            f"Successfully structured {book.filename}: {book_structure['metadata']['totalChapters']} chapters, {book_structure['metadata']['totalPages']} pages"
        )

        return book_structure

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"Error processing {book.filename if book else 'unknown'}: {str(e)}"
        )
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {str(e)}")

    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception as e:
                logger.warning(
                    f"Failed to remove temporary file {temp_file_path}: {str(e)}"
                )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
