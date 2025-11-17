#!/usr/bin/env python3
"""Extract complete 2015 IRC content from ICC Digital Codes using Playwright."""

import asyncio
import json
import sys
import os
from playwright.async_api import async_playwright

# Import the cleaning utility
sys.path.insert(0, os.path.dirname(__file__))
from clean_historical_prompts import clean_historical_prompts

# All IRC 2015 chapters organized by Parts
# Part I - Administrative
# Part II - Definitions
# Part III - Building Planning and Construction
# Part IV - Energy Conservation
# Part V - Mechanical
# Part VI - Fuel Gas
# Part VII - Plumbing
# Part VIII - Electrical

CHAPTERS = [
    # Part I - Administrative
    {'num': 1, 'title': 'Scope and Administration', 'slug': 'chapter-1-scope-and-administration'},

    # Part II - Definitions
    {'num': 2, 'title': 'Definitions', 'slug': 'chapter-2-definitions'},

    # Part III - Building Planning and Construction
    {'num': 3, 'title': 'Building Planning', 'slug': 'chapter-3-building-planning'},
    {'num': 4, 'title': 'Foundations', 'slug': 'chapter-4-foundations'},
    {'num': 5, 'title': 'Floors', 'slug': 'chapter-5-floors'},
    {'num': 6, 'title': 'Wall Construction', 'slug': 'chapter-6-wall-construction'},
    {'num': 7, 'title': 'Wall Covering', 'slug': 'chapter-7-wall-covering'},
    {'num': 8, 'title': 'Roof-Ceiling Construction', 'slug': 'chapter-8-roof-ceiling-construction'},
    {'num': 9, 'title': 'Roof Assemblies', 'slug': 'chapter-9-roof-assemblies'},
    {'num': 10, 'title': 'Chimneys and Fireplaces', 'slug': 'chapter-10-chimneys-and-fireplaces'},

    # Part IV - Energy Conservation
    {'num': 11, 'title': 'Energy Efficiency', 'slug': 'chapter-11-energy-efficiency'},

    # Part V - Mechanical
    {'num': 12, 'title': 'Mechanical Administration', 'slug': 'chapter-12-mechanical-administration'},
    {'num': 13, 'title': 'General Mechanical System Requirements', 'slug': 'chapter-13-general-mechanical-system-requirements'},
    {'num': 14, 'title': 'Heating and Cooling Equipment', 'slug': 'chapter-14-heating-and-cooling-equipment-and-appliances'},
    {'num': 15, 'title': 'Exhaust Systems', 'slug': 'chapter-15-exhaust-systems'},
    {'num': 16, 'title': 'Duct Systems', 'slug': 'chapter-16-duct-systems'},
    {'num': 17, 'title': 'Combustion Air', 'slug': 'chapter-17-combustion-air'},
    {'num': 18, 'title': 'Chimneys and Vents', 'slug': 'chapter-18-chimneys-and-vents'},
    {'num': 19, 'title': 'Special Fuel-Burning Equipment', 'slug': 'chapter-19-special-fuel-burning-equipment'},
    {'num': 20, 'title': 'Boilers and Water Heaters', 'slug': 'chapter-20-boilers-and-water-heaters'},
    {'num': 21, 'title': 'Hydronic Piping', 'slug': 'chapter-21-hydronic-piping'},
    {'num': 22, 'title': 'Special Piping and Storage Systems', 'slug': 'chapter-22-special-piping-and-storage-systems'},
    {'num': 23, 'title': 'Solar Thermal Energy Systems', 'slug': 'chapter-23-solar-thermal-energy-systems'},

    # Part VI - Fuel Gas
    {'num': 24, 'title': 'Fuel Gas', 'slug': 'chapter-24-fuel-gas'},

    # Part VII - Plumbing
    {'num': 25, 'title': 'Plumbing Administration', 'slug': 'chapter-25-plumbing-administration'},
    {'num': 26, 'title': 'General Plumbing Requirements', 'slug': 'chapter-26-general-plumbing-requirements'},
    {'num': 27, 'title': 'Plumbing Fixtures', 'slug': 'chapter-27-plumbing-fixtures'},
    {'num': 28, 'title': 'Water Heaters', 'slug': 'chapter-28-water-heaters'},
    {'num': 29, 'title': 'Water Supply and Distribution', 'slug': 'chapter-29-water-supply-and-distribution'},
    {'num': 30, 'title': 'Sanitary Drainage', 'slug': 'chapter-30-sanitary-drainage'},
    {'num': 31, 'title': 'Vents', 'slug': 'chapter-31-vents'},
    {'num': 32, 'title': 'Traps', 'slug': 'chapter-32-traps'},
    {'num': 33, 'title': 'Storm Drainage', 'slug': 'chapter-33-storm-drainage'},

    # Part VIII - Electrical
    {'num': 34, 'title': 'General Requirements', 'slug': 'chapter-34-general-requirements'},
    {'num': 35, 'title': 'Electrical Definitions', 'slug': 'chapter-35-electrical-definitions'},
    {'num': 36, 'title': 'Services', 'slug': 'chapter-36-services'},
    {'num': 37, 'title': 'Branch Circuit and Feeder Requirements', 'slug': 'chapter-37-branch-circuit-and-feeder-requirements'},
    {'num': 38, 'title': 'Wiring Methods', 'slug': 'chapter-38-wiring-methods'},
    {'num': 39, 'title': 'Power and Lighting Distribution', 'slug': 'chapter-39-power-and-lighting-distribution'},
    {'num': 40, 'title': 'Devices and Luminaires', 'slug': 'chapter-40-devices-and-luminaires'},
    {'num': 41, 'title': 'Appliance Installation', 'slug': 'chapter-41-appliance-installation'},
    {'num': 42, 'title': 'Swimming Pools', 'slug': 'chapter-42-swimming-pools'},
    {'num': 43, 'title': 'Class 2 Remote-Control, Signaling and Power-Limited Circuits', 'slug': 'chapter-43-class-2-remote-control-signaling-and-power-limited-circuits'},
    {'num': 44, 'title': 'Referenced Standards', 'slug': 'chapter-44-referenced-standards'},
]

TOTAL_CHAPTERS = len(CHAPTERS)

async def extract_chapter(page, chapter):
    """Extract a single chapter's complete content."""
    url = f"https://codes.iccsafe.org/content/IRC2015/{chapter['slug']}"

    print(f"[{chapter['num']}/{TOTAL_CHAPTERS}] Extracting Chapter {chapter['num']}: {chapter['title']}...")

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

        # Clean web UI artifacts (historical version prompts)
        content, prompts_removed = clean_historical_prompts(content)
        if prompts_removed > 0:
            print(f"  Cleaned {prompts_removed} historical version prompts")

        # Save chapter to individual file
        chapter_file = f"irc_chapters/chapter_{chapter['num']:02d}.txt"
        os.makedirs('irc_chapters', exist_ok=True)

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
    progress_file = 'irc_extraction_progress.json'
    results = []

    if os.path.exists(progress_file):
        with open(progress_file, 'r') as f:
            results = json.load(f)
            completed = [r['chapter'] for r in results if r.get('success')]
            if completed:
                start_chapter = max(completed) + 1
                print(f"Resuming from chapter {start_chapter}...")

    async with async_playwright() as p:
        print("="*80)
        print("IRC 2015 Full Code Extraction")
        print("="*80)
        print(f"Extracting all {TOTAL_CHAPTERS} chapters...")
        print()

        print("Launching browser...")
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        for chapter in CHAPTERS:
            if chapter['num'] < start_chapter:
                print(f"[{chapter['num']}/{TOTAL_CHAPTERS}] Skipping Chapter {chapter['num']} (already completed)")
                continue

            result = await extract_chapter(page, chapter)
            results.append(result)

            # Save progress after each chapter
            with open(progress_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)

            # Be respectful - pause between requests
            if chapter['num'] < TOTAL_CHAPTERS:
                print(f"  Pausing 3 seconds before next chapter...")
                await asyncio.sleep(3)

        await browser.close()

        # Final summary
        print("\n" + "="*80)
        print("EXTRACTION COMPLETE")
        print("="*80)

        successful = [r for r in results if r.get('success')]
        failed = [r for r in results if not r.get('success')]

        print(f"\n✓ Successfully extracted: {len(successful)}/{TOTAL_CHAPTERS} chapters")
        if failed:
            print(f"✗ Failed: {len(failed)} chapters")
            for r in failed:
                print(f"  - Chapter {r['chapter']}: {r['title']}")

        total_chars = sum(r.get('length', 0) for r in successful)
        print(f"\nTotal content: {total_chars:,} characters")
        print(f"Results saved to: {progress_file}")
        print(f"Chapter files saved to: irc_chapters/")

if __name__ == "__main__":
    asyncio.run(main())
