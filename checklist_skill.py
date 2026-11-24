"""Format supplied text as a checklist without accessing runtime resources."""

MAX_INPUT_CHARACTERS = 4096
MAX_ITEMS = 40
_MARKDOWN_ESCAPES = str.maketrans({char: "\\" + char for char in "\\`*_{}[]()<>#+.!|~&"})


def format_checklist(text, heading):
    if not isinstance(text, str) or len(text) > MAX_INPUT_CHARACTERS:
        raise ValueError(f"Enter at most {MAX_INPUT_CHARACTERS} characters of checklist text.")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("Enter valid Unicode text.") from None
    if any((ord(char) < 32 and char not in "\n\r\t") or ord(char) == 127 for char in text):
        raise ValueError("Checklist text contains unsupported control characters.")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    items = [line.strip() for line in lines if line.strip()]
    if not 1 <= len(items) <= MAX_ITEMS:
        raise ValueError(f"Enter 1 to {MAX_ITEMS} nonempty checklist lines.")
    markdown = [f"## {heading.translate(_MARKDOWN_ESCAPES)}", ""] if heading else []
    markdown.extend("- [ ] " + item.translate(_MARKDOWN_ESCAPES) for item in items)
    return "\n".join(markdown) + "\n"
