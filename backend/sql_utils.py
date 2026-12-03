import re


def extract_sql(text: str) -> str:
    """Extract SQL from a model response, including Markdown code blocks."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Модель не вернула SQL")

    # Prefer a fenced code block, optionally marked as SQL.
    code_block = re.search(
        r"```(?:sql)?\s*(.*?)```",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )

    if code_block:
        sql = code_block.group(1).strip()
    else:
        # Remove explanatory text before the first SELECT.
        match = re.search(r"\bSELECT\b", text, flags=re.IGNORECASE)
        sql = text[match.start():].strip() if match else text.strip()

    return sql.rstrip(";").strip() + ";"
