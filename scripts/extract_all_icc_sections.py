#!/usr/bin/env python3
"""
Extract specific sections from all ICC Digital Codes using Playwright.

This script extracts only the sections needed for Cochise County amendments
from IMC, IEBC, IFC, IECC, IFGC, and ISPSC codes.
"""

import json
import asyncio
import re
from pathlib import Path
from playwright.async_api import async_playwright


# Base URLs for ICC 2015 codes
CODE_URLS = {
    'IMC': 'https://codes.iccsafe.org/content/IMC2015',
    'IEBC': 'https://codes.iccsafe.org/content/IEBC2015',
    'IFC': 'https://codes.iccsafe.org/content/IFC2015',
    'IECC': 'https://codes.iccsafe.org/content/IECC2015',
    'IFGC': 'https://codes.iccsafe.org/content/IFGC2015',
    'ISPSC': 'https://codes.iccsafe.org/content/ISPSC2015',
}

# Chapter slugs for each code
CODE_CHAPTERS = {
    'IMC': {
        1: 'chapter-1-scope-and-administration',
        2: 'chapter-2-definitions',
        5: 'chapter-5-exhaust-systems',
    },
    'IEBC': {
        1: 'chapter-1-scope-and-administration',
        3: 'chapter-3-provisions-for-all-compliance-methods',
        6: 'chapter-6-classification-of-work',
        13: 'chapter-13-performance-compliance-methods',
        14: 'chapter-14-construction-safeguards',
    },
    'IFC': {
        1: 'chapter-1-scope-and-administration',
        5: 'chapter-5-fire-service-features',
        9: 'chapter-9-fire-protection-systems',
        10: 'chapter-10-means-of-egress',
    },
    'IECC': {
        # IECC has different structure - commercial and residential
        'C1': 'chapter-1-ce-scope-and-administration',
        'R4': 'chapter-4-re-residential-energy-efficiency',
    },
    'IFGC': {
        1: 'chapter-1-scope-and-administration',
        3: 'chapter-3-general-regulations',
    },
    'ISPSC': {
        1: 'chapter-1-scope-and-administration',
        2: 'chapter-2-definitions',
        3: 'chapter-3-general-compliance',
    },
}

# Sections needing extraction for each code (from parsed_amendments.json)
SECTIONS_NEEDED = {
    'IMC': {
        1: ['101.1', '103.1', '103.2', '103.3', '106.5.2', '106.5.3'],
        2: ['202'],
        5: ['507.12'],
    },
    'IEBC': {
        1: ['101.1', '101.4.2', '103.1', '103.2', '103.3'],
        3: ['302.2'],
        6: ['609.2'],
        13: ['1301.2'],
        14: ['1401.3.2'],
    },
    'IFC': {
        1: ['101.1', '103.1', '103.2', '103.3', '105.4.1'],
        5: ['503.3'],
        9: ['901.4.6'],
        10: ['1011.7.3'],
    },
    'IECC': {
        'C1': ['C101.1'],
        'R4': ['R401.3', 'R402.1.1', 'R402.2.4', 'R402.4.1.1', 'R402.4.1.2', 'R405.4.2', 'R405.4.3'],
    },
    'IFGC': {
        1: ['101.1', '103.1', '103.2', '103.3', '106.6.2', '106.6.3'],
        3: ['303.7'],
    },
    'ISPSC': {
        1: ['101.1', '103.1', '103.2', '103.3', '105.6.2', '105.6.3'],
        2: ['202'],
        3: ['303.1.3', '305.2.1', '305.5'],
    },
}


async def extract_chapter_content(page, base_url: str, chapter_slug: str, code_name: str, chapter_id):
    """Extract content from a single chapter."""
    url = f"{base_url}/{chapter_slug}"
    print(f"    Fetching {code_name} Chapter {chapter_id}: {url}")

    try:
        await page.goto(url, wait_until='networkidle', timeout=60000)

        # Wait for JavaScript to render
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

        print(f"      Retrieved {len(content)} characters")

        if len(content) < 1000:
            print(f"      WARNING: Content seems short")

        return content
    except Exception as e:
        print(f"    Error fetching chapter: {e}")
        return None


def extract_section_from_content(content: str, section_num: str) -> str:
    """Extract a specific section from chapter content."""
    # Handle special cases like "202" (definitions chapter)
    if section_num == '202':
        # Just extract a portion of the definitions
        if 'DEFINITIONS' in content or '202' in content:
            start = content.find('202')
            if start != -1:
                return content[start:start+500] + "... [truncated - definitions section]"

    # Standard section patterns
    patterns = [
        # "101.1 Title" format - capture until next section
        rf'({re.escape(section_num)}[.\s]+[^\n]+\n(?:.*?)(?=\n\d+\.\d+|SECTION|CHAPTER|\Z))',
        # Just find the section start and extract
        rf'({re.escape(section_num)}[.\s]+[^\n]+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, content, re.DOTALL | re.MULTILINE)
        if match:
            result = match.group(1).strip()
            # Limit to reasonable length
            if len(result) > 3000:
                result = result[:3000] + "... [truncated]"
            return result

    # Simpler approach - find section start
    start_pattern = rf'\b{re.escape(section_num)}\b'
    start_match = re.search(start_pattern, content)
    if start_match:
        start_pos = start_match.start()
        end_pos = min(start_pos + 1500, len(content))
        extract = content[start_pos:end_pos]
        # Try to end at a section boundary
        next_section = re.search(r'\n\d+\.\d+', extract[100:])
        if next_section:
            extract = extract[:100 + next_section.start()]
        return extract.strip()

    return f"[Section {section_num} not found in extracted content]"


async def main():
    """Main extraction function."""
    print("ICC Codes Section Extractor")
    print("=" * 60)
    print("Extracting sections for IMC, IEBC, IFC, IECC, IFGC, ISPSC")
    print()

    script_dir = Path(__file__).parent
    data_dir = script_dir.parent / 'data'

    try:
        async with async_playwright() as p:
            print("Launching browser...")
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            )
            page = await context.new_page()

            all_results = {}

            # Process each code
            for code_name in SECTIONS_NEEDED.keys():
                print(f"\n{'=' * 60}")
                print(f"Processing {code_name}")
                print(f"{'=' * 60}")

                base_url = CODE_URLS[code_name]
                chapters = CODE_CHAPTERS[code_name]
                sections_needed = SECTIONS_NEEDED[code_name]

                extracted_sections = {}

                for chapter_id in sorted(sections_needed.keys(), key=str):
                    chapter_slug = chapters.get(chapter_id)
                    if not chapter_slug:
                        print(f"  Warning: No slug for chapter {chapter_id}")
                        for section in sections_needed[chapter_id]:
                            extracted_sections[section] = f"[No chapter slug for {chapter_id}]"
                        continue

                    sections = sections_needed[chapter_id]
                    print(f"\n  Chapter {chapter_id} - {len(sections)} sections to extract:")

                    # Fetch chapter content
                    content = await extract_chapter_content(page, base_url, chapter_slug, code_name, chapter_id)
                    if not content:
                        print(f"    Failed to fetch chapter {chapter_id}")
                        for section in sections:
                            extracted_sections[section] = f"[Failed to fetch chapter {chapter_id}]"
                        continue

                    # Extract each needed section
                    for section in sections:
                        print(f"    Extracting {section}...", end=' ')
                        section_content = extract_section_from_content(content, section)
                        extracted_sections[section] = section_content
                        status = "OK" if not section_content.startswith('[') else "NOT FOUND"
                        print(f"{len(section_content)} chars [{status}]")

                    # Wait between chapters
                    await asyncio.sleep(3)

                # Save results for this code
                output_file = data_dir / f'{code_name.lower()}_sections.json'
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(extracted_sections, f, indent=2, ensure_ascii=False)

                all_results[code_name] = extracted_sections

                found_count = sum(1 for v in extracted_sections.values() if not v.startswith('['))
                print(f"\n  Saved {found_count}/{len(extracted_sections)} sections to: {output_file.name}")

                # Wait between codes
                print("  Waiting 5 seconds before next code...")
                await asyncio.sleep(5)

            await browser.close()

            # Final summary
            print(f"\n{'=' * 60}")
            print("EXTRACTION COMPLETE - SUMMARY")
            print(f"{'=' * 60}")

            for code_name, sections in all_results.items():
                found = sum(1 for v in sections.values() if not v.startswith('['))
                total = len(sections)
                print(f"  {code_name}: {found}/{total} sections extracted")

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
