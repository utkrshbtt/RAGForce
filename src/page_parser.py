import re


def extract_page_number(
    question: str,
) -> int | None:

    match = re.search(
        r"page\s+(\d+)",
        question.lower(),
    )

    if match:
        return int(match.group(1))

    return None