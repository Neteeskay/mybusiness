import re


def clean_text(value: str | None) -> str:
    if not value:
        return ""
    cleaned = re.sub(r"[<>]", "", value)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned
