#!/usr/bin/env python3
"""
Fix missing sections by searching the correct chapters.

Issues:
- IMC 507.12 - might be in different section numbering format
- IEBC 609.2 - not in chapter 6
- IEBC 1301.2 - not in chapter 13
- IEBC 1401.3.2 - not in chapter 14
"""

import json
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright


async def search_page_for_section(page, url, section_nums):
    """Search a page for specific section numbers."""
    print(f"  Fetching: {url}")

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

        print(f"    Retrieved {len(content)} chars")

        found = {}
        for section in section_nums:
            if section in content:
                found[section] = True
                # Extract the section
                start = content.find(section)
                if start != -1:
                    end = min(start + 1500, len(content))
                    extract = content[start:end]
                    # Try to end at next section
                    import re
                    next_section = re.search(r'\n\d+\.\d+', extract[100:])
                    if next_section:
                        extract = extract[:100 + next_section.start()]
                    found[section] = extract.strip()
                    print(f"    FOUND: {section} ({len(found[section])} chars)")
            else:
                print(f"    NOT FOUND: {section}")

        return found
    except Exception as e:
        print(f"  Error: {e}")
        return {}


async def main():
    """Search for missing sections."""
    print("Fixing Missing Sections")
    print("=" * 60)

    script_dir = Path(__file__).parent
    data_dir = script_dir.parent / 'data'

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        results = {}

        # IMC 507.12 - Try section 507 area
        print("\n1. Searching for IMC 507.12...")
        url = "https://codes.iccsafe.org/content/IMC2015/chapter-5-exhaust-systems"
        # Also check the specific section patterns
        found = await search_page_for_section(page, url, ['507.12', '507.2.12', '507.1.2'])
        if found:
            for k, v in found.items():
                if v != True:
                    results['IMC_507.12'] = v
        await asyncio.sleep(3)

        # IEBC - These are in different chapters
        # 609.2 is probably in Chapter 6, but let's check the title more carefully
        print("\n2. Searching for IEBC 609.2...")
        # Try alteration chapter
        urls_to_try = [
            "https://codes.iccsafe.org/content/IEBC2015/chapter-6-classification-of-work",
            "https://codes.iccsafe.org/content/IEBC2015/chapter-6-repairs",
            "https://codes.iccsafe.org/content/IEBC2015/chapter-7-alterations-level-1",
            "https://codes.iccsafe.org/content/IEBC2015/chapter-8-alterations-level-2",
            "https://codes.iccsafe.org/content/IEBC2015/chapter-9-alterations-level-3",
        ]
        for url in urls_to_try:
            found = await search_page_for_section(page, url, ['609.2'])
            if found and '609.2' in found and found['609.2'] != True:
                results['IEBC_609.2'] = found['609.2']
                break
            await asyncio.sleep(2)

        print("\n3. Searching for IEBC 1301.2...")
        urls_to_try = [
            "https://codes.iccsafe.org/content/IEBC2015/chapter-13-performance-compliance-methods",
            "https://codes.iccsafe.org/content/IEBC2015/chapter-13-relocated-or-moved-buildings",
        ]
        for url in urls_to_try:
            found = await search_page_for_section(page, url, ['1301.2'])
            if found and '1301.2' in found and found['1301.2'] != True:
                results['IEBC_1301.2'] = found['1301.2']
                break
            await asyncio.sleep(2)

        print("\n4. Searching for IEBC 1401.3.2...")
        urls_to_try = [
            "https://codes.iccsafe.org/content/IEBC2015/chapter-14-construction-safeguards",
            "https://codes.iccsafe.org/content/IEBC2015/chapter-14-performance-compliance-methods",
        ]
        for url in urls_to_try:
            found = await search_page_for_section(page, url, ['1401.3.2'])
            if found and '1401.3.2' in found and found['1401.3.2'] != True:
                results['IEBC_1401.3.2'] = found['1401.3.2']
                break
            await asyncio.sleep(2)

        await browser.close()

        # Update the JSON files
        print("\n" + "=" * 60)
        print("Updating JSON files...")

        if 'IMC_507.12' in results:
            imc_file = data_dir / 'imc_sections.json'
            with open(imc_file, 'r') as f:
                imc_data = json.load(f)
            imc_data['507.12'] = results['IMC_507.12']
            with open(imc_file, 'w') as f:
                json.dump(imc_data, f, indent=2, ensure_ascii=False)
            print(f"  Updated IMC 507.12")

        iebc_file = data_dir / 'iebc_sections.json'
        with open(iebc_file, 'r') as f:
            iebc_data = json.load(f)

        updated = False
        for key in ['IEBC_609.2', 'IEBC_1301.2', 'IEBC_1401.3.2']:
            if key in results:
                section = key.replace('IEBC_', '')
                iebc_data[section] = results[key]
                print(f"  Updated IEBC {section}")
                updated = True

        if updated:
            with open(iebc_file, 'w') as f:
                json.dump(iebc_data, f, indent=2, ensure_ascii=False)

        print("\nSummary:")
        for key in ['IMC_507.12', 'IEBC_609.2', 'IEBC_1301.2', 'IEBC_1401.3.2']:
            if key in results:
                print(f"  {key}: FOUND ({len(results[key])} chars)")
            else:
                print(f"  {key}: NOT FOUND")


if __name__ == '__main__':
    asyncio.run(main())
