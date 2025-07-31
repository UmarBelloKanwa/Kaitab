import json
from collections import defaultdict


class PDFBookParser:
    def __init__(self, adobe_json):
        self.data = adobe_json
        self.elements = adobe_json.get("elements", [])
        self.pages = defaultdict(list)
        self.structured = []

    def parse(self):
        # Group elements by page and sort vertically
        for el in self.elements:
            page = el.get("Page", 0)
            top = el.get("Bounds", [0, 0, 0, 0])[1]
            self.pages[page].append((top, el))
        for page in self.pages:
            self.pages[page].sort(key=lambda x: x[0])

        chapters = []
        current_chapter = None
        current_section = None

        def extract_bounds(el):
            bounds = el.get("Bounds", [0, 0, 0, 0])
            return {
                "page": el.get("Page", 0),
                "left": bounds[0],
                "top": bounds[1],
                "width": bounds[2] - bounds[0],
                "height": bounds[3] - bounds[1],
            }

        def extract_style(font):
            style = {}
            if not font:
                return style
            if font.get("weight", 400) >= 700:
                style["bold"] = True
            if font.get("italic", False):
                style["italic"] = True
            if font.get("family_name"):
                style["font_family"] = font["family_name"]
            return style

        for page_num in sorted(self.pages.keys()):
            for _, el in self.pages[page_num]:
                path = el.get("Path", "")
                text = el.get("Text", "").strip()
                text_size = el.get("TextSize", 0)
                font = el.get("Font", {})

                # Position and size
                position = extract_bounds(el)

                # ===== FIGURES (Images) =====
                if "Figure" in path and el.get("filePaths"):
                    figure = {
                        "type": "image",
                        "src": el["filePaths"][0],
                        "caption": text if text else None,
                        "position": position,
                        "attributes": el.get("attributes", {}),
                    }
                    if current_section:
                        current_section.setdefault("content", []).append(figure)
                    elif current_chapter:
                        current_chapter.setdefault("sections", []).append(
                            {"heading": "", "content": [figure]}
                        )
                    continue

                # ===== TABLES =====
                if "Table" in path:
                    table = {
                        "type": "table",
                        "caption": text if text else None,
                        "position": position,
                        "attributes": el.get("attributes", {}),
                    }
                    if current_section:
                        current_section.setdefault("content", []).append(table)
                    elif current_chapter:
                        current_chapter.setdefault("sections", []).append(
                            {"heading": "", "content": [table]}
                        )
                    continue

                # ===== CHAPTER TITLES =====
                if "H1" in path or (text_size >= 14 and "chapter" in text.lower()):
                    if current_chapter:
                        if current_section:
                            current_chapter["sections"].append(current_section)
                            current_section = None
                        chapters.append(current_chapter)
                    current_chapter = {"chapter_title": text, "sections": []}
                    current_section = None
                    continue

                # ===== SECTION HEADINGS =====
                if "H2" in path or (text_size >= 12 and text_size < 14):
                    if current_chapter is None:
                        current_chapter = {
                            "chapter_title": "Untitled Chapter",
                            "sections": [],
                        }
                    if current_section:
                        current_chapter["sections"].append(current_section)
                    current_section = {
                        "heading": text,
                        "content": [],
                        "position": position,
                    }
                    continue

                # ===== PARAGRAPHS / TEXT BLOCKS =====
                if ("P" in path or (text_size < 14 and text)) and text:
                    styled_text = {
                        "type": "text",
                        "text": text,
                        "style": {
                            **extract_style(font),
                            "font_size": text_size,
                        },
                        "position": position,
                    }
                    if current_section is None:
                        current_section = {"heading": "", "content": []}
                    current_section["content"].append(styled_text)
                    continue

        # Append remaining sections and chapters
        if current_section and current_chapter:
            current_chapter["sections"].append(current_section)
        if current_chapter:
            chapters.append(current_chapter)

        self.structured = chapters
        return chapters


# # Usage:
# with open("structuredJson.json", "r", encoding="utf-8") as f:
#     adobe_json = json.load(f)
# parser = PDFBookParser(adobe_json)
# structured_book = parser.parse()
# with open("structured_output.json", "w", encoding="utf-8") as out_f:
#     json.dump(structured_book, out_f, indent=2, ensure_ascii=False)


import json


def adobe_to_custom(adobe_json):
    """
    Convert Adobe PDF Extract JSON to enhanced blog-style book JSON.
    """
    output = {
        "metadata": {
            "title": adobe_json.get("metadata", {}).get("title", "Untitled Book"),
            "author": adobe_json.get("metadata", {}).get("author", "Unknown"),
            "chaptersCount": 0,
            "totalPages": len(adobe_json.get("pages", [])),
            "language": adobe_json.get("metadata", {}).get("language", "en"),
            "direction": adobe_json.get("metadata", {}).get("direction", "ltr"),
            "description": adobe_json.get("metadata", {}).get("description", ""),
            "version": "1.1.0",
            "estimatedReadingTime": "TBD",
            "categories": [],
            "tags": [],
            "keywords": [],
        },
        "chapters": [],
    }

    # Simple heuristic: group elements into chapters based on large headings (font size >= 18)
    chapters = []
    current_chapter = {
        "id": "chapter-1",
        "title": "Introduction",
        "summary": "",
        "tags": [],
        "pages": [],
    }
    chapter_counter = 1

    for page in adobe_json.get("pages", []):
        page_number = page.get("pageNumber", 0)
        elements_out = []
        for el in page.get("elements", []):
            el_type = el.get("type")
            style = el.get("style", {})
            font_size = style.get("fontSize", 12)
            font_weight = style.get("fontWeight", "normal")

            if el_type == "text":
                text_content = el.get("text", "").strip()
                if not text_content:
                    continue

                # Determine semantic content role
                if font_size >= 18:
                    content_role = "heading"
                    # Start a new chapter when heading found
                    if current_chapter["pages"]:
                        chapters.append(current_chapter)
                        chapter_counter += 1
                        current_chapter = {
                            "id": f"chapter-{chapter_counter}",
                            "title": text_content,
                            "summary": "",
                            "tags": [],
                            "pages": [],
                        }
                    else:
                        current_chapter["title"] = text_content
                elif font_size >= 14:
                    content_role = "blockquote"
                else:
                    content_role = "paragraph"

                elem = {
                    "id": f"text-{page_number}-{len(elements_out)+1}",
                    "type": "text",
                    "contentRole": content_role,
                    "text": text_content,
                    "style": {
                        "fontSize": font_size,
                        "fontWeight": font_weight,
                        "fontFamily": style.get("fontFamily", "Georgia"),
                        "color": style.get("color", "#000000"),
                        "textAlign": style.get("textAlign", "left"),
                        "lineHeight": style.get("lineHeight", "1.5em"),
                    },
                }
                elements_out.append(elem)

            elif el_type == "list":
                # Recursive conversion for nested lists
                def convert_list_items(items):
                    out_items = []
                    for item in items:
                        if isinstance(item, dict) and "subItems" in item:
                            out_items.append(
                                {
                                    "text": item.get("text", ""),
                                    "subItems": convert_list_items(
                                        item.get("subItems", [])
                                    ),
                                }
                            )
                        else:
                            out_items.append(item)
                    return out_items

                elem = {
                    "id": f"list-{page_number}-{len(elements_out)+1}",
                    "type": "list",
                    "ordered": el.get("ordered", False),
                    "bulletType": el.get("bulletType", "disc"),
                    "items": convert_list_items(el.get("items", [])),
                    "style": {
                        "fontSize": style.get("fontSize", 14),
                        "fontFamily": style.get("fontFamily", "Georgia"),
                        "color": style.get("color", "#333333"),
                        "paddingLeft": style.get("paddingLeft", "20px"),
                        "marginTop": style.get("marginTop", "10px"),
                        "lineSpacing": style.get("lineSpacing", "1.4em"),
                    },
                }
                elements_out.append(elem)

            elif el_type == "image":
                elem = {
                    "id": f"image-{page_number}-{len(elements_out)+1}",
                    "type": "image",
                    "src": el.get("src", ""),
                    "alt": el.get("alt", "Image"),
                    "caption": el.get("caption", ""),
                    "style": {
                        "width": style.get("width", "auto"),
                        "height": style.get("height", "auto"),
                        "borderRadius": style.get("borderRadius", "0px"),
                        "border": style.get("border", "none"),
                        "margin": style.get("margin", "10px auto"),
                        "display": style.get("display", "block"),
                    },
                }
                elements_out.append(elem)

            elif el_type == "table":
                elem = {
                    "id": f"table-{page_number}-{len(elements_out)+1}",
                    "type": "table",
                    "headers": el.get("headers", []),
                    "rows": el.get("rows", []),
                    "columnStyles": el.get("columnStyles", []),
                    "style": {
                        "fontSize": style.get("fontSize", 14),
                        "fontFamily": style.get("fontFamily", "Verdana"),
                        "borderColor": style.get("borderColor", "#ccc"),
                        "cellPadding": style.get("cellPadding", "10px"),
                        "headerFontWeight": style.get("headerFontWeight", "bold"),
                        "rowStripeColor": style.get("rowStripeColor", "#f5f5f5"),
                    },
                }
                elements_out.append(elem)

            # Add support for footnotes, blockquotes, etc. if needed

        current_chapter["pages"].append(
            {"pageNumber": page_number, "elements": elements_out}
        )

    # Append last chapter
    if current_chapter["pages"]:
        chapters.append(current_chapter)

    output["chapters"] = chapters
    output["metadata"]["chaptersCount"] = len(chapters)

    return output


#  Example usage:
# with open("structuredJson.json", "r", encoding="utf-8") as f:
#     adobe_json = json.load(f)
# converted = adobe_to_custom(adobe_json)
# with open("converted_output.json", "w", encoding="utf-8") as f_out:
#     json.dump(converted, f_out, indent=2, ensure_ascii=False)
