#!/usr/bin/env python3
"""
Extract specific IPC sections from ICC Digital Codes using Playwright.

This script extracts only the sections needed for Cochise County amendments.
"""

import json
import asyncio
import re
from pathlib import Path
from playwright.async_api import async_playwright


# IPC 2015 base URL
IPC_BASE_URL = "https://codes.iccsafe.org/content/IPC2015"

# Chapter slugs for IPC 2015 (these need verification)
IPC_CHAPTERS = {
    1: "chapter-1-scope-and-administration",  # Fixed: was scope-and-general-requirements
    2: "chapter-2-definitions",
    3: "chapter-3-general-regulations",
    4: "chapter-4-fixtures-faucets-and-fixture-fittings",
    5: "chapter-5-water-heaters",
    6: "chapter-6-water-supply-and-distribution",
    7: "chapter-7-sanitary-drainage",
    9: "chapter-9-vents",
    10: "chapter-10-traps-interceptors-and-separators",
    11: "chapter-11-storm-drainage",
    12: "chapter-12-special-piping-and-storage-systems",
    14: "chapter-14-referenced-standards",
}

# Sections needing extraction for amendments (extracted from structured_amendments.json)
SECTIONS_NEEDED = {
    1: ['101.1', '101.2', '101.4.2', '102.1', '103.1', '103.2', '103.3',
        '105.4.1', '105.6.2', '105.6.3', '106.5.2', '106.5.3', '106.6.2',
        '106.6.3', 'C101.1'],
    2: ['202'],  # Definitions
    3: ['301.7', '305.1', '305.4', '305.4.1', '305.6'],
    4: ['403.1', '419.1', '424.1', '424.1.1'],
    5: ['502.6'],
    6: ['604.4', '604.7', '604.8', '607.2', '608.16.2', '608.17.1',
        '608.17.3', '608.17.4', '608.17.5'],
    7: ['704.1', '704.2'],
    9: ['903.1', '903.2', '914.1'],
    10: ['1003.1'],
    11: ['1101.9'],
    12: ['1202.2'],
    14: ['Referenced Standards'],
}


async def extract_chapter_content(page, chapter_num: int, chapter_slug: str):
    """Extract content from a single chapter."""
    url = f"{IPC_BASE_URL}/{chapter_slug}"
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
    # Handle special cases
    if section_num == 'Referenced Standards':
        return "[Standards reference section - see original document]"

    if section_num == 'C101.1':
        # Appendix section
        patterns = [
            rf'(C101\.1[.\s]+[^\n]+\n(?:.*?)(?=\nC?\d+\.\d+|\nAPPENDIX|\Z))',
        ]
    else:
        # Standard section patterns
        patterns = [
            # "101.1 Title" format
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
    print("IPC Section Extractor")
    print("=" * 60)
    print("Extracting specific sections for Cochise County amendments")
    print()

    script_dir = Path(__file__).parent
    output_file = script_dir.parent / 'data' / 'ipc_sections.json'

    try:
        async with async_playwright() as p:
            print("Launching browser...")
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            extracted_sections = {}

            for chapter_num in sorted(SECTIONS_NEEDED.keys()):
                chapter_slug = IPC_CHAPTERS.get(chapter_num)
                if not chapter_slug:
                    print(f"Warning: No slug for chapter {chapter_num}")
                    continue

                print(f"\\nChapter {chapter_num}:")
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

            print(f"\\n{'=' * 60}")
            print(f"Extraction complete!")
            print(f"Saved {len(extracted_sections)} sections to: {output_file}")

            # Show summary
            found_count = sum(1 for v in extracted_sections.values()
                            if not v.startswith('['))
            print(f"\\nExtracted sections: {found_count}/{len(extracted_sections)}")

            for section, content in list(extracted_sections.items())[:10]:
                print(f"  {section}: {len(content)} chars")
            if len(extracted_sections) > 10:
                print(f"  ... and {len(extracted_sections) - 10} more")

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
