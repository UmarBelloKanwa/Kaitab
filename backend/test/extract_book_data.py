import pymupdf4llm
import pathlib

# a = [
#     {
#         "metadata": {
#             "format": "PDF 1.5",
#             "title": "",
#             "author": "",
#             "subject": "",
#             "keywords": "",
#             "creator": "Adobe InDesign 17.1 (Macintosh)",
#             "producer": "Adobe PDF Library 16.0.5",
#             "creationDate": "D:20220224174841-05'00'",
#             "modDate": "D:20220224174842-05'00'",
#             "trapped": "",
#             "encryption": None,
#             "file_path": "adob.pdf",
#             "page_count": 3,
#             "page": 1,
#         },
#         "toc_items": [],
#         "tables": [],
#         "images": [
#             {
#                 "number": 11,
#                 "bbox": Rect(
#                     39.279998779296875,
#                     313.91998291015625,
#                     575.239990234375,
#                     453.571533203125,
#                 ),
#                 "transform": (
#                     535.9600219726562,
#                     0.0,
#                     -0.0,
#                     139.65155029296875,
#                     39.279998779296875,
#                     313.91998291015625,
#                 ),
#                 "width": 994,
#                 "height": 259,
#                 "colorspace": 3,
#                 "cs-name": "ICCBased(RGB,sRGB IEC61966-2.1)",
#                 "xres": 96,
#                 "yres": 96,
#                 "bpc": 8,
#                 "size": 77862,
#                 "has-mask": True,
#             },
#             {
#                 "number": 10,
#                 "bbox": Rect(
#                     310.2799987792969,
#                     485.27996826171875,
#                     545.760009765625,
#                     616.5526123046875,
#                 ),
#                 "transform": (
#                     235.47999572753906,
#                     0.0,
#                     -0.0,
#                     131.27264404296875,
#                     310.2799987792969,
#                     485.27996826171875,
#                 ),
#                 "width": 456,
#                 "height": 256,
#                 "colorspace": 3,
#                 "cs-name": "ICCBased(RGB,sRGB IEC61966-2.1)",
#                 "xres": 96,
#                 "yres": 96,
#                 "bpc": 8,
#                 "size": 69828,
#                 "has-mask": True,
#             },
#         ],
#         "graphics": [],
#         "text": "# **About PDF Extract API**\n\n## Structured Information Output Format **Introduction** Extracted content is output in a structured JSON file, with tables optionally included as CSV or XLSX files and images saved as PNG files, so developers can easily store, analyze, and manipulate the data in a variety of downstream systems. Examples include databas- es, systems of record, CRM, ERP, NLP, RPA as well as ML models and analytic tools.\n\n![](images/adob.pdf-0-0.png)\n\n**The output of an SDK extract operation is a zip pack-**\n**age containing the following:**\n\n\nThe structuredData.json file with the extracted content\n& PDF element structure. See the JSON schema for\na description of the default output. (Please refer the\nStyling JSON schema for a description of the output\nwhen the styling option is enabled.)\n\n\nA renditions folder(s) containing renditions for each\nelement type selected as input. The folder name is\neither “tables” or “figures” depending on your specified\nelement type. Each folder contains renditions with\nfilenames that correspond to the element information\nin the JSON file.\n\n\n_© 2022 Adobe. All rights reserved._\n\n\n\n1\n\n\n\n![](images/adob.pdf-0-1.png)\n",
#         "words": [],
#     },
#     {
#         "metadata": {
#             "format": "PDF 1.5",
#             "title": "",
#             "author": "",
#             "subject": "",
#             "keywords": "",
#             "creator": "Adobe InDesign 17.1 (Macintosh)",
#             "producer": "Adobe PDF Library 16.0.5",
#             "creationDate": "D:20220224174841-05'00'",
#             "modDate": "D:20220224174842-05'00'",
#             "trapped": "",
#             "encryption": None,
#             "file_path": "adob.pdf",
#             "page_count": 3,
#             "page": 2,
#         },
#         "toc_items": [],
#         "tables": [],
#         "images": [],
#         "graphics": [],
#         "text": "## **List of key components**\n\nThe following is a summary of key components in the extracted JSON:\n\n\n- Elements: Ordered list of semantic elements (like headings, paragraphs, tables, figures) found in the\ndocument, on the basis of position in the structure tree of the document. The output does not include\nheaders or footers. In addition, headings that repeat across pages are reported for the first occurrence\nonly.\n\n\n- Bounds: Bounding box enclosing the content items forming this element. Not reported for elements\nwhich don’t have any content items (like empty table cells).\n\n\n- Font: Font description for the font associated with the first character. Only reported for text elements.\n\n\n- TextSize: Text size (in points) of the last character. Only reported for text elements.\n\n\n- Attributes: Includes additional properties like line height and text alignment.\n\n\n- Path: The Path describes the location of elements in the structure tree including the element type and\nthe instance number. Element types are based on the ISO standard [1], a summary is included for convenience.\n\n\n- Text: Text for the element in UTF-8 format, only reported for text elements. When inline elements are\nreported separately from parent block element, then this value has references to those inline ele\nments.\n\n\n- Figures: Identified as a Figure in the Path attribute, saved as a PNG in the figures folder with the filename identified in the filePaths attribute.\n\n\n- Tables: Identified as a Table in the Path attribute, saved as a .CSV, .XLSX, and .PNG in the tables folder\nwith the filename identified in the filePaths attribute.\n\n\n- FilePaths: List of file paths to additional output files (images and spreadsheets)\n\n\n- Pages: A list of properties for each page of the PDF including page number, width, height, and rotation.\n\n\n- Reading Order: The reading order of content within columns, across page breaks, and inclusive of\nasides is represented by the order of the elements in the Elements array. In the normal mode, exceptions can occur for elements extracted from their container (eg. A reference link in the middle of a\nparagraph). However, the order is preserved in Styling mode where all Elements and their Kids are\nrepresented in the natural reading order.\n\n\n_**How are businesses using PDF Extract API?**_\n\n\n_Some common and relevant use cases include: loan document workflows, content based process_\n_automation, data analysis, processing employee resumes, field service management, and stream-_\n_line procurement processes._\n\n\n1 ISO 32000-2 defines PDF 2.0 and is the first PDF specification entirely developed under the ISO open consensus-based process.\n\n\n_© 2022 Adobe. All rights reserved._\n\n\n\n2\n\n\n",
#         "words": [],
#     },
#     {
#         "metadata": {
#             "format": "PDF 1.5",
#             "title": "",
#             "author": "",
#             "subject": "",
#             "keywords": "",
#             "creator": "Adobe InDesign 17.1 (Macintosh)",
#             "producer": "Adobe PDF Library 16.0.5",
#             "creationDate": "D:20220224174841-05'00'",
#             "modDate": "D:20220224174842-05'00'",
#             "trapped": "",
#             "encryption": None,
#             "file_path": "adob.pdf",
#             "page_count": 3,
#             "page": 3,
#         },
#         "toc_items": [],
#         "tables": [
#             {
#                 "bbox": (
#                     36.47999954223633,
#                     57.8499755859375,
#                     575.5208129882812,
#                     689.3499145507812,
#                 ),
#                 "rows": 24,
#                 "columns": 3,
#             }
#         ],
#         "images": [],
#         "graphics": [],
#         "text": "|SUMMARY OF ELEMENT TYPES|Col2|Col3|\n|---|---|---|\n|CATEGORY|ELEMENT TYPE|DESCRIPTION|\n|Aside|Aside|Content which is not part of regular content fow of the document|\n|Figure|Figure|Non-refowable constructs like graphs, images, fowcharts|\n|Footnote|Footnote|Footnote|\n|Headings`|H|Beginning of heading|\n|Headings`|H1|Heading Level 1|\n|Headings`|H2|Heading Level 2|\n|Headings`|etc|Heading Level X|\n|List|L|Beginning of list|\n|List|Li|List Item|\n|List|Lbi|List Item label|\n|List|Lbody|List Item body|\n|Paragraph|P|Paragraph|\n|Paragraph|ParagraphSpan|Denotes part of a paragraph. Reported when paragraph is broken<br>(generally due to page break or column break)|\n|Reference|Reference|Link|\n|Section|Sect|Logical section of the document|\n|StyleSpan|StyleSpan|Denotes diference in styling of text relative to the parent container|\n|Sub|Sub|Single line of a multiline paragraph (e.g. addresses). Such paras are created<br>in html using <br> inside <p> tags|\n|Table|Table|Beginning of table|\n|Table|TD|Table cell|\n|Table|TH|Table header cell|\n|Table|TR|Table row|\n|Title|Title|Title of the document. Tis is the most prominent heading which can<br>defne the whole document.|\n\n\n_© 2022 Adobe. All rights reserved._ 3\n\n\n",
#         "words": [],
#     },
# ]


# md_text = pymupdf4llm.to_markdown(
#     doc="adob.pdf",
#     write_images=True,
#     page_chunks=True,  # Output is list of dicts with 'markdown' key
#     image_path="images",
#     image_format="png",
#     dpi=300,
#     force_text=True,
# )
# print(md_text)



# -------------------------
# Improved Gemini call
# # -------------------------
# def clean_book_json_data(chunk_data):
#     prompt = (
#         "The following is structured information extracted from a PDF file. "
#         "Please organize it into JSON according to the provided schema, keeping style data. "
#         "Here is the content:\n\n"
#         f"{json.dumps(chunk_data, separators=(',', ':'))}"
#     )

#     response = client.models.generate_content(
#         model="gemini-2.5-flash",
#         contents=prompt,
#         config=types.GenerateContentConfig(
#             response_mime_type="application/json",
#             response_schema=book_response_schema,
#         ),
#     )
#     try:
#         return json.loads(response.text)
#     except Exception as e:
#         print(f"⚠️ Gemini JSON parse error: {e}")
#         return None


# # -------------------------
# # Chunking with real char size
# # -------------------------
# def sliding_markdown_chunks(pages, char_limit=25000, overlap=2):
#     chunks = []
#     current = []
#     current_size = 0
#     chapter_num = 1

#     for page in pages:
#         page_str = json.dumps(page, separators=(",", ":"))
#         page_size = len(page_str)

#         # Start new chunk if adding this page would exceed limit
#         if current and current_size + page_size > char_limit:
#             section_id = str(uuid.uuid4())
#             chunks.append(
#                 (
#                     f"# Chapter {chapter_num}\n<!-- section_id: {section_id} -->\n{json.dumps(current, separators=(',', ':'))}",
#                     section_id,
#                     chapter_num,
#                 )
#             )
#             chapter_num += 1
#             current = current[-overlap:]  # keep overlap pages
#             current_size = sum(
#                 len(json.dumps(p, separators=(",", ":"))) for p in current
#             )

#         current.append(page)
#         current_size += page_size

#     # Last chunk
#     if current:
#         section_id = str(uuid.uuid4())
#         chunks.append(
#             (
#                 json.dumps(current, separators=(",", ":")), 
#                 section_id,
#                 chapter_num,
#             )
#         )

#     return chunks


# # -------------------------
# # Merge parts (same as before)
# # -------------------------
# def merge_structured_parts(parts):
#     final_chapters = []
#     section_counter = 1
#     element_counter = 1
#     chapter_counter = 1

#     for part in parts:
#         if not part:  # skip None results
#             continue
#         part_chapters = part.get("chapters", [])
#         for chapter in part_chapters:
#             chapter["id"] = chapter_counter
#             chapter_counter += 1
#             for section in chapter.get("sections", []):
#                 section["id"] = f"sec-{section_counter}"
#                 section_counter += 1
#                 for element in section.get("elements", []):
#                     element["id"] = element_counter
#                     element_counter += 1
#             final_chapters.append(chapter)

#     metadata = parts[0].get("metadata", {}) if parts else {}
#     metadata["totalChapters"] = len(final_chapters)
#     metadata["totalPages"] = sum(c.get("pagesCount", 1) for c in final_chapters)

#     return {"metadata": metadata, "chapters": final_chapters}


# # -------------------------
# # Parallel book processing
# # -------------------------


# def normalize_for_json(obj):
#     """Recursively convert PyMuPDF Rects and other non-serializable objects to JSON-safe values."""
#     if isinstance(obj, dict):
#         return {k: normalize_for_json(v) for k, v in obj.items()}
#     elif isinstance(obj, list):
#         return [normalize_for_json(v) for v in obj]
#     elif hasattr(obj, "is_rect") or obj.__class__.__name__ == "Rect":
#         # Convert Rect to list of floats
#         return [float(obj.x0), float(obj.y0), float(obj.x1), float(obj.y1)]
#     else:
#         return obj


# def book_to_json(file_path, tmp_dir):
#     document = pymupdf4llm.to_markdown(
#         doc=file_path,
#         write_images=True,
#         page_chunks=True,
#         image_path=tmp_dir,
#         image_format="png",
#         dpi=300,
#         force_text=True,
#     )

#     document = normalize_for_json(document)

#     chunks = sliding_markdown_chunks(document, char_limit=25000, overlap=1)
#     print(f"📄 Total chunks to process: {len(chunks)}")

#     partial_jsons = []
#     with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
#         futures = {
#             executor.submit(clean_book_json_data, chunk[0]): chunk for chunk in chunks
#         }
#         for future in concurrent.futures.as_completed(futures):
#             result = future.result()
#             partial_jsons.append(result)

#     merged_book = merge_structured_parts(partial_jsons)
#     return merged_book


# # -------------------------
# # Run the process
# # -------------------------
# if __name__ == "__main__":
#     book_json = book_to_json("adob.pdf", "images")
#     with open("final_structured_book.json", "w", encoding="utf8") as f:
#         json.dump(book_json, f, ensure_ascii=False, indent=2) these codes are now faster than before 
