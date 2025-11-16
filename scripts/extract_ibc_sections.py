#!/usr/bin/env python3
"""
Extract specific IBC sections from ICC Digital Codes using Playwright.

This script extracts only the sections needed for Cochise County amendments.
"""

import json
import asyncio
import re
from pathlib import Path
from playwright.async_api import async_playwright


# IBC 2015 base URL
IBC_BASE_URL = "https://codes.iccsafe.org/content/IBC2015P4"

# Chapter slugs for IBC 2015 (verified correct URLs)
IBC_CHAPTERS = {
    1: "chapter-1-scope-and-administration",
    3: "chapter-3-use-and-occupancy-classification",
    4: "chapter-4-special-detailed-requirements-based-on-use-and-occupancy",
    7: "chapter-7-fire-and-smoke-protection-features",
    9: "chapter-9-fire-protection-systems",
    10: "chapter-10-means-of-egress",
    18: "chapter-18-soils-and-foundations",
    24: "chapter-24-glass-and-glazing",
    29: "chapter-29-plumbing-systems",
    31: "chapter-31-special-construction",
}

# Sections needing extraction for amendments (from parsed_amendments.json)
# Organized by chapter
SECTIONS_NEEDED = {
    1: ['101.1', '101.4.4', '102.6', '103.1', '103.3', '109.3', '110.3.7'],
    3: ['310.5.1'],
    4: ['406.3.4', '406.3.4.1'],
    7: ['718.1'],
    9: ['903.2.4', '903.2.7', '903.2.9', '903.2.11.3'],
    10: ['1008.3.3', '1013.2'],
    18: ['1807.1', '1809.1'],
    24: ['2406.3'],
    29: ['2902.2'],
    31: ['3109'],
}


async def extract_chapter_content(page, chapter_num: int, chapter_slug: str):
    """Extract content from a single chapter."""
    url = f"{IBC_BASE_URL}/{chapter_slug}"
    print(f"  Fetching Chapter {chapter_num}: {url}")

    try:
        await page.goto(url, wait_until='networkidle', timeout=60000)

        # Wait for JavaScript to render
        print(f"    Waiting for content to render...")
        await asyncio.sleep(5)

        # Extract text content
        content = await page.evaluate("""
            () => {
                const selectors = [
                    '.content-body',
                    '.code-content',
                    '#content',
                    '.main-content',
                    'article',
                    'main',
                    '.container'
                ];

                for (const selector of selectors) {
                    const el = document.querySelector(selector);
                    if (el && el.innerText.length > 500) {
                        return el.innerText;
                    }
                }
                return document.body.innerText;
            }
        """)

        print(f"    Retrieved {len(content)} characters")

        if len(content) < 1000:
            print(f"    WARNING: Content seems short. First 300 chars: {content[:300]}")

        return content
    except Exception as e:
        print(f"  Error fetching chapter {chapter_num}: {e}")
        return None


def extract_section_from_content(content: str, section_num: str) -> str:
    """Extract a specific section from chapter content."""
    # Standard section patterns
    patterns = [
        # "101.1 Title" format - capture until next section
        rf'({re.escape(section_num)}[.\s]+[^\n]+\n(?:.*?)(?=\n\d+\.\d+|\nSECTION|\nCHAPTER|\Z))',
        # Just find the section start and extract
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

    # Simpler approach - find section start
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
    """Main extraction function."""
    print("IBC Section Extractor")
    print("=" * 60)
    print("Extracting specific sections for Cochise County amendments")
    print()

    script_dir = Path(__file__).parent
    output_file = script_dir.parent / 'data' / 'ibc_sections.json'

    try:
        async with async_playwright() as p:
            print("Launching browser...")
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            extracted_sections = {}

            for chapter_num in sorted(SECTIONS_NEEDED.keys()):
                chapter_slug = IBC_CHAPTERS.get(chapter_num)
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
            found_count = sum(1 for v in extracted_sections.values()
                            if not v.startswith('['))
            print(f"\nExtracted sections: {found_count}/{len(extracted_sections)}")

            for section, content in sorted(extracted_sections.items()):
                status = "OK" if not content.startswith('[') else "MISSING"
                print(f"  {section}: {len(content)} chars [{status}]")

    except ImportError:
        print("ERROR: Playwright not installed")
        print("Install with: poetry add playwright && poetry run playwright install chromium")
        return
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    asyncio.run(main())
