import re
import unicodedata


def generate_slug(text: str) -> str:
    text = text.strip()  # ✅ remove leading/trailing spaces
    
    # Normalize to ASCII
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")

    # Remove anything not a-z, 0-9, or dot
    text = re.sub(r"[^a-zA-Z0-9.]", "", text)

    # Lowercase the result
    text = text.lower()
    
    parts = text.split('.')
    if len(parts) > 2:
        text = parts[0] + '.' + ''.join(parts[1:])  # Keep only first dot
    return text
