#!/usr/bin/env python3
"""Extract 2015 IBC content from ICC Digital Codes using Playwright."""

import asyncio
import json
import sys
from playwright.async_api import async_playwright

# IBC 2015 chapters
CHAPTERS = [
    {'num': 1, 'title': 'Scope and Administration', 'slug': 'chapter-1-scope-and-administration'},
    {'num': 2, 'title': 'Definitions', 'slug': 'chapter-2-definitions'},
    {'num': 3, 'title': 'Use and Occupancy Classification', 'slug': 'chapter-3-use-and-occupancy-classification'},
    {'num': 4, 'title': 'Special Detailed Requirements Based on Use and Occupancy', 'slug': 'chapter-4-special-detailed-requirements-based-on-use-and-occupancy'},
    {'num': 5, 'title': 'General Building Heights and Areas', 'slug': 'chapter-5-general-building-heights-and-areas'},
    {'num': 6, 'title': 'Types of Construction', 'slug': 'chapter-6-types-of-construction'},
    {'num': 7, 'title': 'Fire and Smoke Protection Features', 'slug': 'chapter-7-fire-and-smoke-protection-features'},
    {'num': 8, 'title': 'Interior Finishes', 'slug': 'chapter-8-interior-finishes'},
    {'num': 9, 'title': 'Fire Protection Systems', 'slug': 'chapter-9-fire-protection-systems'},
    {'num': 10, 'title': 'Means of Egress', 'slug': 'chapter-10-means-of-egress'},
    # More chapters would go here...
]

async def extract_chapter(page, chapter):
    """Extract a single chapter's content."""
    url = f"https://codes.iccsafe.org/content/IBC2015P4/{chapter['slug']}"

    print(f"Extracting Chapter {chapter['num']}: {chapter['title']}...")

    try:
        await page.goto(url, wait_until="networkidle", timeout=30000)

        # Wait for content to load
        await page.wait_for_selector('.code-content, .section-content, article, main', timeout=10000)

        # Extract the main content
        content = await page.evaluate('''() => {
            // Try different selectors for content
            const selectors = [
                '.code-content',
                '.section-content',
                'article',
                'main',
                '.content',
                '#content'
            ];

            for (const selector of selectors) {
                const el = document.querySelector(selector);
                if (el && el.innerText.length > 100) {
                    return {
                        text: el.innerText,
                        html: el.innerHTML
                    };
                }
            }

            // Fallback: get body text
            return {
                text: document.body.innerText,
                html: document.body.innerHTML.substring(0, 5000)
            };
        }''')

        return {
            'chapter': chapter['num'],
            'title': chapter['title'],
            'url': url,
            'content': content['text'][:5000] if content else None,  # Limit to first 5000 chars for now
            'success': True
        }

    except Exception as e:
        print(f"  Error: {e}")
        return {
            'chapter': chapter['num'],
            'title': chapter['title'],
            'url': url,
            'error': str(e),
            'success': False
        }

async def main():
    """Main extraction function."""
    async with async_playwright() as p:
        print("Launching browser...")
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Extract first 3 chapters as a test
        results = []
        for chapter in CHAPTERS[:3]:
            result = await extract_chapter(page, chapter)
            results.append(result)
            await asyncio.sleep(2)  # Be respectful, don't hammer the server

        await browser.close()

        # Save results
        print("\n" + "="*80)
        print("EXTRACTION RESULTS")
        print("="*80)

        for result in results:
            if result['success']:
                print(f"\n✓ Chapter {result['chapter']}: {result['title']}")
                print(f"  Content length: {len(result.get('content', ''))} chars")
                print(f"  Preview: {result.get('content', '')[:200]}...")
            else:
                print(f"\n✗ Chapter {result['chapter']}: {result['title']}")
                print(f"  Error: {result.get('error')}")

        with open('ibc_extracted.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        print(f"\n✓ Results saved to ibc_extracted.json")

if __name__ == "__main__":
    asyncio.run(main())
