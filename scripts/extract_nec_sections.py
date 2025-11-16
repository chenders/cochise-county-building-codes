#!/usr/bin/env python3
"""
Extract NEC 2014 sections from NFPA free access.

URL: https://link.nfpa.org/free-access/publications/70/2014
"""

import json
import asyncio
import re
from pathlib import Path
from playwright.async_api import async_playwright


# NEC 2014 articles needed (from parsed_amendments.json)
NEC_ARTICLES_NEEDED = [
    '210.8',      # GFCI protection
    '210.52',     # Dwelling unit receptacle outlets
    '210.70',     # Lighting outlets required
    '215.2',      # Feeder ampacity
    '230.6',      # Service cables
    '230.70',     # Service disconnecting means (multiple refs)
    '230.79',     # Rating of disconnect
    '230.90',     # Service overcurrent protection
    '250.50',     # Grounding electrode system
    '408',        # Panelboards (Article 408)
    '410.16',     # Luminaires in clothes closets
    '410.30',     # Supports
    '450.13',     # Transformer accessibility
    '720.11',     # Cables less than 50 volts
]


async def main():
    """Extract NEC 2014 sections."""
    print("NEC 2014 Section Extractor")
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
        page.set_default_timeout(60000)

        extracted = {}

        # Try to access the free NEC 2014
        url = "https://link.nfpa.org/free-access/publications/70/2014"
        print(f"Fetching: {url}")

        try:
            await page.goto(url, wait_until='networkidle', timeout=90000)
            await asyncio.sleep(10)  # Wait for NFPA's app to load

            # Check if we're on the right page
            title = await page.title()
            print(f"  Page title: {title}")

            # Get page content
            content = await page.evaluate("() => document.body.innerText")
            print(f"  Retrieved {len(content)} characters")

            if len(content) < 1000:
                print("  WARNING: Content seems short. May need authentication.")
                print(f"  First 500 chars: {content[:500]}")

                # NFPA likely requires JavaScript login or redirect
                # Save what we have for analysis
                extracted['_error'] = "NFPA free access may require user authentication or terms acceptance"
                extracted['_content_sample'] = content[:2000]
            else:
                # Try to extract article sections
                for article in NEC_ARTICLES_NEEDED:
                    # Try multiple patterns
                    patterns = [
                        rf'({re.escape(article)}[.\s]+[^\n]+(?:\n(?!\d+\.\d+).*)*)',
                        rf'(Article\s*{re.escape(article)}[.\s]+[^\n]+)',
                        rf'({re.escape(article)}\s+[A-Z][^\n]+)',
                    ]

                    found = False
                    for pattern in patterns:
                        match = re.search(pattern, content, re.MULTILINE)
                        if match:
                            extract = match.group(1).strip()[:2000]
                            extracted[article] = extract
                            print(f"  Found {article}: {len(extract)} chars")
                            found = True
                            break

                    if not found and article in content:
                        # Simple extraction
                        start = content.find(article)
                        if start != -1:
                            extract = content[start:start+1500]
                            extracted[article] = extract.strip()
                            print(f"  Found {article} (simple): {len(extract)} chars")
                            found = True

                    if not found:
                        extracted[article] = f"[Article {article} not found - may need manual extraction]"
                        print(f"  NOT FOUND: {article}")

        except Exception as e:
            print(f"  Error: {e}")
            import traceback
            traceback.print_exc()
            extracted['_error'] = str(e)

        await browser.close()

        # Save results
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(extracted, f, indent=2, ensure_ascii=False)

        found_count = sum(1 for k, v in extracted.items()
                         if not k.startswith('_') and not v.startswith('['))
        print(f"\nSaved to: {output_file}")
        print(f"Found: {found_count}/{len(NEC_ARTICLES_NEEDED)} articles")


if __name__ == '__main__':
    asyncio.run(main())
