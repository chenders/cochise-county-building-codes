#!/usr/bin/env python3
"""
Extract TINY (Appendix Q) sections from 2018 IRC.

Cochise County adopted Appendix Q from the 2018 IRC for tiny houses.
"""

import json
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright


async def main():
    """Extract Appendix Q sections from 2018 IRC."""
    print("TINY (2018 IRC Appendix Q) Section Extractor")
    print("=" * 60)

    script_dir = Path(__file__).parent
    output_file = script_dir.parent / 'data' / 'tiny_sections.json'

    # Sections needed (from parsed_amendments.json):
    # 1. Section 101.1 - replace second sentence
    # 2. Section 102.1 - delete second sentence
    # 3. "About this appendix" - replace first sentence

    async with async_playwright() as p:
        print("Launching browser...")
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        extracted = {}

        # Try to fetch Appendix Q from 2018 IRC
        url = "https://codes.iccsafe.org/content/IRC2018/appendix-q-tiny-houses"
        print(f"Fetching: {url}")

        try:
            await page.goto(url, wait_until='networkidle', timeout=60000)
            await asyncio.sleep(5)

            content = await page.evaluate("""
                () => {
                    const selectors = ['.content-body', '.code-content', '#content',
                                       '.main-content', 'article', 'main', '.container'];
                    for (const sel of selectors) {
                        const el = document.querySelector(sel);
                        if (el && el.innerText.length > 500) return el.innerText;
                    }
                    return document.body.innerText;
                }
            """)

            print(f"  Retrieved {len(content)} characters")

            # Extract specific sections
            import re

            # AQ101.1
            if 'AQ101.1' in content or '101.1' in content:
                match = re.search(r'(AQ?101\.1[.\s]+[^\n]+(?:\n(?!AQ?\d+\.\d+).*)*)', content)
                if match:
                    extracted['AQ101.1'] = match.group(1).strip()[:1500]
                    print(f"  Found AQ101.1: {len(extracted['AQ101.1'])} chars")

            # AQ102.1
            if 'AQ102.1' in content or '102.1' in content:
                match = re.search(r'(AQ?102\.1[.\s]+[^\n]+(?:\n(?!AQ?\d+\.\d+).*)*)', content)
                if match:
                    extracted['AQ102.1'] = match.group(1).strip()[:1500]
                    print(f"  Found AQ102.1: {len(extracted['AQ102.1'])} chars")

            # About this appendix / general info
            if 'tiny house' in content.lower():
                # Get the intro paragraph
                start = content.lower().find('tiny house')
                if start > 0:
                    start = max(0, start - 100)
                extract = content[start:start+1000]
                extracted['about'] = extract.strip()
                print(f"  Found about section: {len(extracted['about'])} chars")

            # Also save the full appendix content for reference
            extracted['full_appendix'] = content[:10000] if len(content) > 10000 else content
            print(f"  Saved full appendix: {len(extracted['full_appendix'])} chars")

        except Exception as e:
            print(f"  Error: {e}")
            import traceback
            traceback.print_exc()

        await browser.close()

        # Save results
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(extracted, f, indent=2, ensure_ascii=False)

        print(f"\nSaved to: {output_file}")
        print(f"Sections extracted: {list(extracted.keys())}")


if __name__ == '__main__':
    asyncio.run(main())
