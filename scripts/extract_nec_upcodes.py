#!/usr/bin/env python3
"""
Extract NEC 2014 sections from UpCodes using Playwright.

UpCodes uses semantic URLs for NEC sections.
"""

import json
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright


# Map of NEC sections to UpCodes URLs
NEC_SECTION_URLS = {
    '210.8': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/2/wiring-and-protection#210.8',
    '210.52': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/2/wiring-and-protection#210.52',
    '210.70': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/2/wiring-and-protection#210.70',
    '215.2': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/2/wiring-and-protection#215.2',
    '230.6': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/2/wiring-and-protection#230.6',
    '230.70': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/2/wiring-and-protection#230.70',
    '230.79': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/2/wiring-and-protection#230.79',
    '230.90': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/2/wiring-and-protection#230.90',
    '250.50': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/2/wiring-and-protection#250.50',
    '408': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/4/equipment-for-general-use#408',
    '410.16': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/4/equipment-for-general-use#410.16',
    '410.30': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/4/equipment-for-general-use#410.30',
    '450.13': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/4/equipment-for-general-use#450.13',
    '720.11': 'https://up.codes/viewer/nfpa/nfpa-70-2014/chapter/7/special-conditions#720.11',
}


async def extract_section(page, section_num, url):
    """Extract a specific NEC section from UpCodes."""
    print(f"  Fetching {section_num}: {url}")

    try:
        await page.goto(url, wait_until='networkidle', timeout=60000)
        await asyncio.sleep(5)

        # Try to find the section content
        content = await page.evaluate(f"""
            () => {{
                // Look for the specific section anchor
                const anchor = document.getElementById('{section_num}');
                if (anchor) {{
                    // Get the section and following content
                    let text = '';
                    let el = anchor;
                    let count = 0;
                    while (el && count < 20) {{
                        text += el.textContent + '\\n';
                        el = el.nextElementSibling;
                        count++;
                    }}
                    return text;
                }}

                // Alternative: search for the section number in the page
                const allText = document.body.innerText;
                const idx = allText.indexOf('{section_num}');
                if (idx !== -1) {{
                    return allText.substring(idx, Math.min(idx + 3000, allText.length));
                }}

                return '[Section not found]';
            }}
        """)

        if content and not content.startswith('['):
            # Trim to reasonable length
            if len(content) > 3000:
                content = content[:3000] + '... [truncated]'
            print(f"    Found: {len(content)} chars")
            return content.strip()
        else:
            print(f"    NOT FOUND")
            return f"[Section {section_num} not found on page]"

    except Exception as e:
        print(f"    Error: {e}")
        return f"[Error fetching {section_num}: {e}]"


async def main():
    """Extract NEC sections from UpCodes."""
    print("NEC 2014 Section Extractor (UpCodes)")
    print("=" * 60)

    script_dir = Path(__file__).parent
    output_file = script_dir.parent / 'data' / 'nec_sections.json'

    async with async_playwright() as p:
        print("Launching browser...")
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        )
        page = await context.new_page()

        extracted = {}

        # Process each section
        for section_num, url in NEC_SECTION_URLS.items():
            content = await extract_section(page, section_num, url)
            extracted[section_num] = content
            await asyncio.sleep(3)

        await browser.close()

        # Save results
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(extracted, f, indent=2, ensure_ascii=False)

        found_count = sum(1 for v in extracted.values() if not v.startswith('['))
        print(f"\n{'=' * 60}")
        print(f"Saved to: {output_file}")
        print(f"Found: {found_count}/{len(NEC_SECTION_URLS)} sections")

        for section, content in extracted.items():
            status = "OK" if not content.startswith('[') else "NOT FOUND"
            print(f"  {section}: {len(content)} chars [{status}]")


if __name__ == '__main__':
    asyncio.run(main())
