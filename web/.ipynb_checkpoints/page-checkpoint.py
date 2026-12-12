# ============================================================
# 2. Universal Web Page Fetcher
# ============================================================
import asyncio
import json
import re
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError



async def fetch_page(url: str) -> dict:
    """
    Fetches a webpage using Playwright.
    Works with many static and JavaScript-rendered career pages.
    """

    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Please provide a valid HTTP or HTTPS URL.")

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=True
        )

        context = await browser.new_context(
            viewport={"width": 1440, "height": 1000},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            )
        )

        page = await context.new_page()

        try:
            response = await page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=45000
            )

            # Allow client-rendered content some time to appear.
            await page.wait_for_timeout(2500)

            html = await page.content()

            try:
                visible_text = await page.locator("body").inner_text(
                    timeout=10000
                )
            except PlaywrightTimeoutError:
                visible_text = ""

            page_title = await page.title()

            return {
                "requested_url": url,
                "final_url": page.url,
                "page_title": page_title,
                "status_code": response.status if response else None,
                "html": html,
                "visible_text": visible_text,
            }

        finally:
            await context.close()
            await browser.close()


# ============================================================
# 3. Generic Content Extractor
# ============================================================

def extract_json_ld(soup: BeautifulSoup) -> list[dict]:
    """
    Extracts structured JSON-LD data without assuming
    a particular website's HTML layout.
    """

    results = []

    for script in soup.find_all("script", type="application/ld+json"):
        raw_json = script.string or script.get_text()
        try:
            data = json.loads(raw_json)
        except (json.JSONDecodeError, TypeError):
            continue

        objects = data if isinstance(data, list) else [data]

        for item in objects:
            if isinstance(item, dict):
                description = item.get("description")
                if isinstance(description, str):
                    description_soup = BeautifulSoup(
                        description,
                        "html.parser",
                    )
                    for tag in description_soup.find_all(href=True):
                        del tag["href"]

                    # Remove image filename references that may appear as
                    # plain text in a description, including query strings.
                    description_text = str(description_soup)
                    description_text = re.sub(
                        r"(?i)\b[^\s<>\"']+\.(?:jpg|png)(?:\?[^\s<>\"']*)?",
                        "",
                        description_text,
                    )
                    description_soup = BeautifulSoup(
                        description_text,
                        "html.parser",
                    )
                    item["description"] = str(description_soup)

                results.append(item)

    return results


def extract_metadata(soup: BeautifulSoup) -> dict:
    """
    Extracts common metadata fields.
    These are supplementary, not mandatory.
    """

    metadata = {}

    if soup.title:
        metadata["title"] = soup.title.get_text(strip=True)

    for tag in soup.find_all("meta"):
        name = (
            tag.get("name")
            or tag.get("property")
            or tag.get("itemprop")
        )

        content = tag.get("content")

        if name and content:
            metadata[name.lower()] = content.strip()

    return metadata


def clean_visible_text(text: str) -> str:
    """
    Removes repetitive whitespace and basic page noise.
    Does not depend on any career website's class names.
    """

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    lines = []

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        # Remove some common cookie / navigation boilerplate.
        if line.lower() in {
            "cookie settings",
            "accept all cookies",
            "privacy policy",
            "skip to main content",
        }:
            continue

        lines.append(line)

    return "\n".join(lines)


def extract_page_content(page_data: dict) -> str:
    """
    Builds content for the LLM from:
    - JSON-LD structured data
    - Metadata
    - Visible text

    JSON-LD and metadata are extracted before scripts and
    other HTML elements are removed.
    """

    soup = BeautifulSoup(page_data["html"], "html.parser")

    # Link destinations are not useful to the extracted page content. Remove
    # href attributes before extracting metadata or structured data.
    for tag in soup.find_all(href=True):
        del tag["href"]

    json_ld = extract_json_ld(soup)
    metadata = extract_metadata(soup)

    # Remove scripts only after extracting JSON-LD.
    for tag in soup([
        "script",
        "style",
        "noscript",
        "svg",
        "nav",
        "footer",
    ]):
        tag.decompose()

    body_text = clean_visible_text(
        page_data.get("visible_text", "")
    )

    # Fallback if Playwright body text is unavailable.
    if not body_text:
        body_text = clean_visible_text(
            soup.get_text(separator="\n", strip=True)
        )

    content = {
        "requested_url": page_data["requested_url"],
        "final_url": page_data["final_url"],
        "page_title": page_data["page_title"],
        "status_code": page_data["status_code"],
        "metadata": metadata,
        "structured_data": json_ld,
        "visible_text": body_text,
    }

    return json.dumps(
        content,
        ensure_ascii=False,
        indent=2
    )

if __name__ == '__main__':
    async def main() -> None:
        print("Fetching webpage...")
        page_data = await fetch_page("https://careers.publicisgroupe.com/jobs/145307?lang=en-us&iis=LinkedIn+Apply&iisn=LinkedIn+Apply&mode=apply")
        print("Extracting page content...")
        page_content = extract_page_content(page_data)
        print(page_content)

    asyncio.run(main())
