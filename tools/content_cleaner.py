import re
import requests
import trafilatura
from bs4 import BeautifulSoup


def clean_text(text):
    """
    Remove unnecessary whitespace and common web noise.
    """

    if not text:
        return ""

    # Remove excessive spaces and line breaks
    text = re.sub(r"\s+", " ", text)

    # Remove common promotional/noise phrases
    noise_phrases = [
        "subscribe to our newsletter",
        "sign up for our newsletter",
        "cookie policy",
        "accept cookies",
        "terms of service",
        "all rights reserved",
        "follow us on",
        "advertisement",
        "advertising",
    ]

    for phrase in noise_phrases:
        text = re.sub(
            re.escape(phrase),
            "",
            text,
            flags=re.IGNORECASE
        )

    return text.strip()


def extract_main_content(url):
    """
    Try to extract main article content directly from a webpage.
    """

    try:
        response = requests.get(
            url,
            timeout=10,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        response.raise_for_status()

        html = response.text

        # Try Trafilatura first
        text = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=True
        )

        # BeautifulSoup fallback
        if not text:
            soup = BeautifulSoup(html, "html.parser")

            for element in soup([
                "script",
                "style",
                "nav",
                "footer",
                "header",
                "aside",
                "form"
            ]):
                element.decompose()

            text = soup.get_text(" ")

        return clean_text(text)

    except Exception as error:
        print(f"Direct extraction failed: {url}")
        return ""


def clean_search_results(results, min_length=200):
    """
    Clean Tavily search results.

    Priority:
    1. Use Tavily content.
    2. If Tavily content is too short, try webpage extraction.
    3. Remove duplicates.
    4. Remove very short results.
    """

    cleaned_results = []
    seen_urls = set()

    for index, result in enumerate(results, start=1):

        url = result.get("url", "").strip()

        if not url:
            continue

        # Remove duplicate URLs
        if url in seen_urls:
            continue

        seen_urls.add(url)

        print(f"\nCleaning source {index}:")
        print(url)

        # First use Tavily's content
        content = result.get("content", "").strip()

        if content:
            content = clean_text(content)

        # If Tavily content is insufficient,
        # try direct webpage extraction
        if len(content) < min_length:

            print("Tavily content is short. Trying webpage extraction...")

            extracted = extract_main_content(url)

            if len(extracted) > len(content):
                content = extracted

        # Skip useless/very short results
        if len(content) < min_length:
            print("Skipped: insufficient content")
            continue

        cleaned_results.append({
            "title": result.get("title", "").strip(),
            "url": url,
            "query": result.get("query", "").strip(),
            "score": result.get("score", 0),
            "clean_content": content
        })

        print("Cleaned successfully")

    return cleaned_results


if __name__ == "__main__":

    # Simple local test
    test_text = """
    This is useful research information.

    Subscribe to our newsletter.
    Advertisement.

    Online learning can influence student engagement
    through motivation, interaction, and teacher support.
    """

    print("=" * 60)
    print("TESTING NOISE REMOVAL")
    print("=" * 60)

    cleaned = clean_text(test_text)

    print("\nOriginal text:")
    print(test_text)

    print("\nCleaned text:")
    print(cleaned)

    print("\nNoise removal test completed successfully!")