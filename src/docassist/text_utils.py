def normalize_whitespace(text : str) -> str :
    """Collapse every run of whitespace into a single space and strip the ends."""
    return " ".join(text.split())
