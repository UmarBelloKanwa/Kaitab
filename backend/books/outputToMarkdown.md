# **About PDF Extract API**

## Structured Information Output Format **Introduction** Extracted content is output in a structured JSON file, with tables optionally included as CSV or XLSX files and images saved as PNG files, so developers can easily store, analyze, and manipulate the data in a variety of downstream systems. Examples include databas- es, systems of record, CRM, ERP, NLP, RPA as well as ML models and analytic tools.

![](images/adob.pdf-0-0.png)

**The output of an SDK extract operation is a zip pack-**
**age containing the following:**


The structuredData.json file with the extracted content
& PDF element structure. See the JSON schema for
a description of the default output. (Please refer the
Styling JSON schema for a description of the output
when the styling option is enabled.)


A renditions folder(s) containing renditions for each
element type selected as input. The folder name is
either “tables” or “figures” depending on your specified
element type. Each folder contains renditions with
filenames that correspond to the element information
in the JSON file.


_© 2022 Adobe. All rights reserved._



1



![](images/adob.pdf-0-1.png)
## **List of key components**

The following is a summary of key components in the extracted JSON:


- Elements: Ordered list of semantic elements (like headings, paragraphs, tables, figures) found in the
document, on the basis of position in the structure tree of the document. The output does not include
headers or footers. In addition, headings that repeat across pages are reported for the first occurrence
only.


- Bounds: Bounding box enclosing the content items forming this element. Not reported for elements
which don’t have any content items (like empty table cells).


- Font: Font description for the font associated with the first character. Only reported for text elements.


- TextSize: Text size (in points) of the last character. Only reported for text elements.


- Attributes: Includes additional properties like line height and text alignment.


- Path: The Path describes the location of elements in the structure tree including the element type and
the instance number. Element types are based on the ISO standard [1], a summary is included for convenience.


- Text: Text for the element in UTF-8 format, only reported for text elements. When inline elements are
reported separately from parent block element, then this value has references to those inline ele
ments.


- Figures: Identified as a Figure in the Path attribute, saved as a PNG in the figures folder with the filename identified in the filePaths attribute.


- Tables: Identified as a Table in the Path attribute, saved as a .CSV, .XLSX, and .PNG in the tables folder
with the filename identified in the filePaths attribute.


- FilePaths: List of file paths to additional output files (images and spreadsheets)


- Pages: A list of properties for each page of the PDF including page number, width, height, and rotation.


- Reading Order: The reading order of content within columns, across page breaks, and inclusive of
asides is represented by the order of the elements in the Elements array. In the normal mode, exceptions can occur for elements extracted from their container (eg. A reference link in the middle of a
paragraph). However, the order is preserved in Styling mode where all Elements and their Kids are
represented in the natural reading order.


_**How are businesses using PDF Extract API?**_


_Some common and relevant use cases include: loan document workflows, content based process_
_automation, data analysis, processing employee resumes, field service management, and stream-_
_line procurement processes._


1 ISO 32000-2 defines PDF 2.0 and is the first PDF specification entirely developed under the ISO open consensus-based process.


_© 2022 Adobe. All rights reserved._



2


|SUMMARY OF ELEMENT TYPES|Col2|Col3|
|---|---|---|
|CATEGORY|ELEMENT TYPE|DESCRIPTION|
|Aside|Aside|Content which is not part of regular content fow of the document|
|Figure|Figure|Non-refowable constructs like graphs, images, fowcharts|
|Footnote|Footnote|Footnote|
|Headings`|H|Beginning of heading|
|Headings`|H1|Heading Level 1|
|Headings`|H2|Heading Level 2|
|Headings`|etc|Heading Level X|
|List|L|Beginning of list|
|List|Li|List Item|
|List|Lbi|List Item label|
|List|Lbody|List Item body|
|Paragraph|P|Paragraph|
|Paragraph|ParagraphSpan|Denotes part of a paragraph. Reported when paragraph is broken<br>(generally due to page break or column break)|
|Reference|Reference|Link|
|Section|Sect|Logical section of the document|
|StyleSpan|StyleSpan|Denotes diference in styling of text relative to the parent container|
|Sub|Sub|Single line of a multiline paragraph (e.g. addresses). Such paras are created<br>in html using <br> inside <p> tags|
|Table|Table|Beginning of table|
|Table|TD|Table cell|
|Table|TH|Table header cell|
|Table|TR|Table row|
|Title|Title|Title of the document. Tis is the most prominent heading which can<br>defne the whole document.|


_© 2022 Adobe. All rights reserved._ 3


