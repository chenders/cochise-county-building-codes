#!/usr/bin/env python3
"""
Extract specific IRC sections from ICC Digital Codes using Playwright.

This script extracts only the sections needed for Cochise County amendments,
not the entire code book.
"""

import json
import asyncio
import re
from pathlib import Path
from playwright.async_api import async_playwright


# IRC 2015 base URL (corrected - no P5 suffix)
IRC_BASE_URL = "https://codes.iccsafe.org/content/IRC2015"

# Chapter slugs for IRC 2015
IRC_CHAPTERS = {
    1: "chapter-1-scope-and-administration",
    3: "chapter-3-building-planning",
    6: "chapter-6-wall-construction",
    11: "chapter-11-energy-efficiency",  # Deleted by amendment
    36: "chapter-36-services",  # Part VIII Electrical
    39: "chapter-39-power-and-lighting-distribution",
    40: "chapter-40-devices-and-luminaires",
}

# Sections needing extraction for amendments
SECTIONS_NEEDED = {
    1: ['R101.1', 'R103.1', 'R105.2', 'R108.3'],
    3: ['R301.2', 'R302.6', 'R314.6'],  # R301.2(1) is Table R301.2(1)
    6: ['R606.11', 'R606.12.2.3.3'],
    36: ['E3601.6.2', 'E3602.1', 'E3608.1'],
    39: ['E3901.2.2', 'E3901.10'],
    40: ['E4003.12'],
}


async def extract_chapter_content(page, chapter_num: int, chapter_slug: str):
    """Extract content from a single chapter."""
    url = f"{IRC_BASE_URL}/{chapter_slug}"
    print(f"  Fetching Chapter {chapter_num}: {url}")

    try:
        await page.goto(url, wait_until='networkidle', timeout=60000)

        # Wait longer for JavaScript to render content
        print(f"    Waiting for content to render...")
        await asyncio.sleep(5)

        # Try multiple selectors for ICC's dynamic content
        content = await page.evaluate("""
            () => {
                // ICC Digital Codes uses various content containers
                const selectors = [
                    '.content-body',
                    '.code-content',
                    '#content',
                    '.main-content',
                    'article',
                    '[data-content]',
                    'main',
                    '.container'
                ];

                for (const selector of selectors) {
                    const el = document.querySelector(selector);
                    if (el && el.innerText.length > 500) {
                        return el.innerText;
                    }
                }

                // Fallback to body but try to exclude navigation
                const body = document.body;
                return body.innerText;
            }
        """)

        print(f"    Retrieved {len(content)} characters")

        # Debug: save first 500 chars
        if len(content) < 1000:
            print(f"    WARNING: Content seems short. First 300 chars: {content[:300]}")

        return content
    except Exception as e:
        print(f"  Error fetching chapter {chapter_num}: {e}")
        return None


def extract_section_from_content(content: str, section_num: str) -> str:
    """Extract a specific section from chapter content."""
    # Patterns to find section headers
    patterns = [
        # IRC format: R101.1 Title or [A]R101.1 Title
        rf'(\[?[A-Z]?\]?\s*{re.escape(section_num)}[.\s]+[^\n]+\n(?:.*?)(?=\n\[?[A-Z]?\]?\s*R?\d+\.\d+|\nSECTION|\nCHAPTER|\Z))',
        # Electrical format: E3601.6.2 Title
        rf'({re.escape(section_num)}[.\s]+[^\n]+\n(?:.*?)(?=\nE?\d+\.\d+|\nSECTION|\nCHAPTER|\Z))',
    ]

    for pattern in patterns:
        match = re.search(pattern, content, re.DOTALL | re.MULTILINE)
        if match:
            return match.group(1).strip()

    # Try simpler pattern - just find the section start
    start_pattern = rf'{re.escape(section_num)}[.\s]+'
    start_match = re.search(start_pattern, content)
    if start_match:
        # Extract next ~2000 chars (rough section size)
        start_pos = start_match.start()
        end_pos = min(start_pos + 2000, len(content))
        return content[start_pos:end_pos].split('\n\nR')[0].strip()

    return f"[Section {section_num} not found in extracted content]"


async def main():
    """Main extraction function."""
    print("IRC Section Extractor")
    print("=" * 60)
    print("Extracting specific sections for Cochise County amendments")
    print()

    script_dir = Path(__file__).parent
    output_file = script_dir.parent / 'data' / 'irc_sections.json'

    # Check if Playwright is available
    try:
        async with async_playwright() as p:
            print("Launching browser...")
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            extracted_sections = {}

            for chapter_num in sorted(SECTIONS_NEEDED.keys()):
                chapter_slug = IRC_CHAPTERS.get(chapter_num)
                if not chapter_slug:
                    print(f"Warning: No slug for chapter {chapter_num}")
                    continue

                print(f"\nChapter {chapter_num}:")
                sections = SECTIONS_NEEDED[chapter_num]

                # Fetch chapter content
                content = await extract_chapter_content(page, chapter_num, chapter_slug)
                if not content:
                    print(f"  Failed to fetch chapter {chapter_num}")
                    for section in sections:
                        extracted_sections[section] = f"[Failed to fetch chapter {chapter_num}]"
                    continue

                # Extract each needed section
                for section in sections:
                    print(f"  Extracting {section}...")
                    section_content = extract_section_from_content(content, section)
                    extracted_sections[section] = section_content
                    print(f"    Extracted {len(section_content)} characters")

                # Be respectful - wait between chapters
                print("  Waiting 5 seconds before next chapter...")
                await asyncio.sleep(5)

            await browser.close()

            # Save results
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(extracted_sections, f, indent=2, ensure_ascii=False)

            print(f"\n{'=' * 60}")
            print(f"Extraction complete!")
            print(f"Saved {len(extracted_sections)} sections to: {output_file}")

            # Show summary
            print(f"\nExtracted sections:")
            for section, content in extracted_sections.items():
                print(f"  {section}: {len(content)} chars")

    except ImportError:
        print("ERROR: Playwright not installed")
        print("Install with: pip install playwright && python -m playwright install chromium")
        return
    except Exception as e:
        print(f"ERROR: {e}")
        print("\nNote: ICC Digital Codes may require:")
        print("  - Accepting terms of service")
        print("  - Handling rate limiting")
        print("  - Login for certain features")


if __name__ == '__main__':
    asyncio.run(main())
