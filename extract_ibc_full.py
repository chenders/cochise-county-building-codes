#!/usr/bin/env python3
"""Extract complete 2015 IBC content from ICC Digital Codes using Playwright."""

import asyncio
import json
import sys
import os
from playwright.async_api import async_playwright

# All IBC 2015 chapters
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
    {'num': 11, 'title': 'Accessibility', 'slug': 'chapter-11-accessibility'},
    {'num': 12, 'title': 'Interior Environment', 'slug': 'chapter-12-interior-environment'},
    {'num': 13, 'title': 'Energy Efficiency', 'slug': 'chapter-13-energy-efficiency'},
    {'num': 14, 'title': 'Exterior Walls', 'slug': 'chapter-14-exterior-walls'},
    {'num': 15, 'title': 'Roof Assemblies and Rooftop Structures', 'slug': 'chapter-15-roof-assemblies-and-rooftop-structures'},
    {'num': 16, 'title': 'Structural Design', 'slug': 'chapter-16-structural-design'},
    {'num': 17, 'title': 'Special Inspections and Tests', 'slug': 'chapter-17-special-inspections-and-tests'},
    {'num': 18, 'title': 'Soils and Foundations', 'slug': 'chapter-18-soils-and-foundations'},
    {'num': 19, 'title': 'Concrete', 'slug': 'chapter-19-concrete'},
    {'num': 20, 'title': 'Aluminum', 'slug': 'chapter-20-aluminum'},
    {'num': 21, 'title': 'Masonry', 'slug': 'chapter-21-masonry'},
    {'num': 22, 'title': 'Steel', 'slug': 'chapter-22-steel'},
    {'num': 23, 'title': 'Wood', 'slug': 'chapter-23-wood'},
    {'num': 24, 'title': 'Glass and Glazing', 'slug': 'chapter-24-glass-and-glazing'},
    {'num': 25, 'title': 'Gypsum Board, Gypsum Panel Products and Plaster', 'slug': 'chapter-25-gypsum-board-gypsum-panel-products-and-plaster'},
    {'num': 26, 'title': 'Plastic', 'slug': 'chapter-26-plastic'},
    {'num': 27, 'title': 'Electrical', 'slug': 'chapter-27-electrical'},
    {'num': 28, 'title': 'Mechanical Systems', 'slug': 'chapter-28-mechanical-systems'},
    {'num': 29, 'title': 'Plumbing Systems', 'slug': 'chapter-29-plumbing-systems'},
    {'num': 30, 'title': 'Elevators and Conveying Systems', 'slug': 'chapter-30-elevators-and-conveying-systems'},
    {'num': 31, 'title': 'Special Construction', 'slug': 'chapter-31-special-construction'},
    {'num': 32, 'title': 'Encroachments Into the Public Right-of-Way', 'slug': 'chapter-32-encroachments-into-the-public-right-of-way'},
    {'num': 33, 'title': 'Safeguards During Construction', 'slug': 'chapter-33-safeguards-during-construction'},
    {'num': 34, 'title': 'Reserved', 'slug': 'chapter-34-reserved'},
    {'num': 35, 'title': 'Referenced Standards', 'slug': 'chapter-35-referenced-standards'},
]

async def extract_chapter(page, chapter):
    """Extract a single chapter's complete content."""
    url = f"https://codes.iccsafe.org/content/IBC2015P4/{chapter['slug']}"

    print(f"[{chapter['num']}/35] Extracting Chapter {chapter['num']}: {chapter['title']}...")

    try:
        await page.goto(url, wait_until="networkidle", timeout=60000)

        # Wait for content to load
        await page.wait_for_selector('body', timeout=10000)

        # Give it a moment for dynamic content
        await asyncio.sleep(2)

        # Extract the main content - try multiple strategies
        content = await page.evaluate('''() => {
            // Remove navigation, headers, footers
            const toRemove = document.querySelectorAll('header, footer, nav, .sidebar, .navigation, .breadcrumb');
            toRemove.forEach(el => el.style.display = 'none');

            // Try to find the main content area
            const selectors = [
                'main',
                'article',
                '.code-content',
                '.content-main',
                '#content',
                '.main-content',
                'body'
            ];

            for (const selector of selectors) {
                const el = document.querySelector(selector);
                if (el && el.innerText.length > 200) {
                    return el.innerText;
                }
            }

            return document.body.innerText;
        }''')

        # Save chapter to individual file
        chapter_file = f"ibc_chapters/chapter_{chapter['num']:02d}.txt"
        os.makedirs('ibc_chapters', exist_ok=True)

        with open(chapter_file, 'w', encoding='utf-8') as f:
            f.write(f"CHAPTER {chapter['num']}\n")
            f.write(f"{chapter['title'].upper()}\n")
            f.write("=" * 80 + "\n\n")
            f.write(content)

        print(f"  ✓ Saved {len(content):,} characters to {chapter_file}")

        return {
            'chapter': chapter['num'],
            'title': chapter['title'],
            'url': url,
            'length': len(content),
            'file': chapter_file,
            'success': True
        }

    except Exception as e:
        print(f"  ✗ Error: {e}")
        return {
            'chapter': chapter['num'],
            'title': chapter['title'],
            'url': url,
            'error': str(e),
            'success': False
        }

async def main():
    """Main extraction function."""

    # Check if we should resume
    start_chapter = 1
    if os.path.exists('extraction_progress.json'):
        with open('extraction_progress.json', 'r') as f:
            progress = json.load(f)
            completed = [r['chapter'] for r in progress if r.get('success')]
            if completed:
                start_chapter = max(completed) + 1
                print(f"Resuming from chapter {start_chapter}...")

    async with async_playwright() as p:
        print("Launching browser...")
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Extract all chapters
        results = []

        for chapter in CHAPTERS:
            if chapter['num'] < start_chapter:
                print(f"[{chapter['num']}/35] Skipping Chapter {chapter['num']} (already completed)")
                continue

            result = await extract_chapter(page, chapter)
            results.append(result)

            # Save progress after each chapter
            with open('extraction_progress.json', 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)

            # Be respectful - pause between requests
            if chapter['num'] < len(CHAPTERS):
                print(f"  Pausing 3 seconds before next chapter...")
                await asyncio.sleep(3)

        await browser.close()

        # Final summary
        print("\n" + "="*80)
        print("EXTRACTION COMPLETE")
        print("="*80)

        successful = [r for r in results if r.get('success')]
        failed = [r for r in results if not r.get('success')]

        print(f"\n✓ Successfully extracted: {len(successful)}/35 chapters")
        if failed:
            print(f"✗ Failed: {len(failed)} chapters")
            for r in failed:
                print(f"  - Chapter {r['chapter']}: {r['title']}")

        total_chars = sum(r.get('length', 0) for r in successful)
        print(f"\nTotal content: {total_chars:,} characters")
        print(f"Results saved to: extraction_progress.json")
        print(f"Chapter files saved to: ibc_chapters/")

if __name__ == "__main__":
    asyncio.run(main())
