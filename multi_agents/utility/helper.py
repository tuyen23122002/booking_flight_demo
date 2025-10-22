from typing import Any

from bs4 import BeautifulSoup


def extract_information(html: str) -> dict[str, Any]:
    """
    Extracts key information from an HTML string.

    Args:
        html (str): The HTML content to extract information from.

    Returns:
        dict: A dictionary with:
            - "paragraphs": A list of text from all <p> tags.
            - "headers": A list of text from all header tags (h1-h6).
            - "links": A list of dictionaries for each <a> tag with "text" and "href".
    """
    soup = BeautifulSoup(html, "html.parser")

    # Extract paragraphs text
    paragraphs = [p.get_text(strip=True) for p in soup.find_all("p")]

    # Extract headers (h1-h6)
    headers = []
    for level in range(1, 7):
        headers.extend([header.get_text(strip=True) for header in soup.find_all(f"h{level}")])

    # Extract links with their text and href attribute
    links = []
    for link in soup.find_all("a"):
        links.append({"text": link.get_text(strip=True), "href": link.get("href")})

    return {"paragraphs": paragraphs, "headers": headers, "links": links}
