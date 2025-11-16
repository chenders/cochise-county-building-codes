#!/usr/bin/env python3
"""
Retry extracting IBC sections from chapters that need longer load times.

Uses extended wait times to allow JavaScript to fully render.
"""

import json
import asyncio
import re
from pathlib import Path
from playwright.async_api import async_playwright


# IBC 2015 base URL
IBC_BASE_URL = "https://codes.iccsafe.org/content/IBC2015P4"

# Chapters that returned minimal content - corrected slugs
RETRY_CHAPTERS = {
    3: {
        'slug': "chapter-3-use-and-occupancy-classification",
        'sections': ['310.5.1']
    },
    4: {
        'slug': "chapter-4-special-detailed-requirements-based-on-use-and-occupancy",
        'sections': ['406.3.4', '406.3.4.1']
    },
    9: {
        'slug': "chapter-9-fire-protection-systems",
        'sections': ['903.2.4', '903.2.7', '903.2.9', '903.2.11.3']
    },
}


async def extract_chapter_with_long_wait(page, chapter_num: int, chapter_slug: str):
    """Extract content from a chapter with extended wait times."""
    url = f"{IBC_BASE_URL}/{chapter_slug}"
    print(f"  Fetching Chapter {chapter_num}: {url}")

    try:
        # Navigate with extended timeout
        await page.goto(url, wait_until='networkidle', timeout=120000)

        # Wait longer for JavaScript to render - some pages need more time
        print(f"    Waiting 15 seconds for initial render...")
        await asyncio.sleep(15)

        # Scroll to trigger any lazy loading
        print(f"    Scrolling to trigger lazy loading...")
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
        await asyncio.sleep(5)
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(10)

        # Try to click any "expand" or "show more" buttons
        try:
            expand_buttons = await page.query_selector_all('button:has-text("Expand"), button:has-text("Show"), .expand-btn')
            for btn in expand_buttons[:5]:  # Click first 5 if found
                await btn.click()
                await asyncio.sleep(2)
        except:
            pass

        # Extract text content with multiple selector attempts
        content = await page.evaluate("""
            () => {
                // Try multiple selectors
                const selectors = [
                    '.content-body',
                    '.code-content',
                    '#mainContent',
                    '#content',
                    '.main-content',
                    'article',
                    'main',
                    '.container',
                    '#app',
                    '.viewer-content'
                ];

                for (const selector of selectors) {
                    const el = document.querySelector(selector);
                    if (el && el.innerText.length > 1000) {
                        return el.innerText;
                    }
                }

                // Last resort - get all text from body
                return document.body.innerText;
            }
        """)

        print(f"    Retrieved {len(content)} characters")

        # Check if we got meaningful content
        if len(content) < 5000:
            print(f"    WARNING: Content still seems short.")
            print(f"    First 500 chars: {content[:500]}")

            # Try getting page title to verify we're on right page
            title = await page.title()
            print(f"    Page title: {title}")

        return content
    except Exception as e:
        print(f"  Error fetching chapter {chapter_num}: {e}")
        import traceback
        traceback.print_exc()
        return None


def extract_section_from_content(content: str, section_num: str) -> str:
    """Extract a specific section from chapter content."""
    # Try multiple patterns
    patterns = [
        # "903.2.4 Group F-1" format
        rf'({re.escape(section_num)}[\s.]+[^\n]+(?:\n(?!(?:\d+\.\d+\s)).*)*)',
        # Section with title
        rf'({re.escape(section_num)}[.\s]+[^\n]+\n(?:.*?)(?=\n\d+\.\d+|\nSECTION|\nCHAPTER|\Z))',
        # Just the section line
        rf'({re.escape(section_num)}[.\s]+[^\n]+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, content, re.DOTALL | re.MULTILINE)
        if match:
            result = match.group(1).strip()
            # Limit to reasonable length
            if len(result) > 5000:
                result = result[:5000] + "... [truncated]"
            return result

    # Simpler approach - find section start and take next 2000 chars
    start_pattern = rf'\b{re.escape(section_num)}\b'
    start_match = re.search(start_pattern, content)
    if start_match:
        start_pos = start_match.start()
        end_pos = min(start_pos + 2000, len(content))
        extract = content[start_pos:end_pos]
        # Try to end at a section boundary
        next_section = re.search(r'\n\d+\.\d+', extract[100:])
        if next_section:
            extract = extract[:100 + next_section.start()]
        return extract.strip()

    return f"[Section {section_num} not found in extracted content]"


async def main():
    """Main extraction function with extended waits."""
    print("IBC Missing Sections Extractor")
    print("=" * 60)
    print("Retrying chapters with extended wait times")
    print()

    script_dir = Path(__file__).parent
    output_file = script_dir.parent / 'data' / 'ibc_sections.json'

    # Load existing sections
    with open(output_file, 'r', encoding='utf-8') as f:
        existing_sections = json.load(f)

    print(f"Loaded {len(existing_sections)} existing sections")

    try:
        async with async_playwright() as p:
            print("Launching browser...")
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                # Mimic real browser
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            page = await context.new_page()

            # Set longer timeouts
            page.set_default_timeout(120000)

            updated_sections = {}

            for chapter_num, chapter_info in RETRY_CHAPTERS.items():
                print(f"\nChapter {chapter_num}:")
                chapter_slug = chapter_info['slug']
                sections = chapter_info['sections']

                # Fetch chapter content with extended wait
                content = await extract_chapter_with_long_wait(page, chapter_num, chapter_slug)
                if not content:
                    print(f"  Failed to fetch chapter {chapter_num}")
                    continue

                # Extract each needed section
                for section in sections:
                    print(f"  Extracting {section}...")
                    section_content = extract_section_from_content(content, section)

                    if not section_content.startswith('['):
                        updated_sections[section] = section_content
                        print(f"    SUCCESS! Extracted {len(section_content)} characters")
                    else:
                        print(f"    NOT FOUND in content")

                # Wait between chapters
                print("  Waiting 10 seconds before next chapter...")
                await asyncio.sleep(10)

            await browser.close()

            # Update existing sections with new data
            for section, content in updated_sections.items():
                existing_sections[section] = content

            # Save updated results
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(existing_sections, f, indent=2, ensure_ascii=False)

            print(f"\n{'=' * 60}")
            print(f"Extraction complete!")
            print(f"Updated {len(updated_sections)} sections")

            # Show summary
            for section in sorted(updated_sections.keys()):
                print(f"  {section}: {len(updated_sections[section])} chars")

            # Check remaining missing
            missing = []
            for chapter_info in RETRY_CHAPTERS.values():
                for section in chapter_info['sections']:
                    if existing_sections.get(section, '').startswith('['):
                        missing.append(section)

            if missing:
                print(f"\nStill missing: {missing}")
            else:
                print(f"\nAll sections now extracted!")

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    asyncio.run(main())
