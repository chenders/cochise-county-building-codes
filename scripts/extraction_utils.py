#!/usr/bin/env python3
"""
Shared utilities for extracting ICC building codes using Playwright.

This module provides common functions for extracting code content from
ICC Digital Codes (codes.iccsafe.org) for various code editions (IBC, IRC, IPC, etc.).
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional


async def extract_chapter(page, chapter: Dict[str, Any], base_url: str, code_name: str,
                         total_chapters: int, output_dir: str) -> Dict[str, Any]:
    """Extract a single chapter's complete content.

    Args:
        page: Playwright page object
        chapter: Dict with 'num', 'title', 'slug' keys
        base_url: Base URL for the code (e.g., 'https://codes.iccsafe.org/content/IBC2015P4')
        code_name: Name of code for display (e.g., 'IBC', 'IRC')
        total_chapters: Total number of chapters being extracted
        output_dir: Directory to save chapter files

    Returns:
        Dict with extraction results
    """
    url = f"{base_url}/{chapter['slug']}"

    print(f"[{chapter['num']}/{total_chapters}] Extracting Chapter {chapter['num']}: {chapter['title']}...")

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
        chapter_file = f"{output_dir}/chapter_{chapter['num']:02d}.txt"
        os.makedirs(output_dir, exist_ok=True)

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


async def extract_all_chapters(
    chapters: List[Dict[str, Any]],
    base_url: str,
    code_name: str,
    output_dir: str,
    progress_file: str,
    delay_seconds: int = 3
) -> List[Dict[str, Any]]:
    """Extract all chapters from a building code.

    Args:
        chapters: List of chapter dicts with 'num', 'title', 'slug' keys
        base_url: Base URL for the code
        code_name: Name of code for display
        output_dir: Directory to save chapter files
        progress_file: File to save extraction progress
        delay_seconds: Seconds to wait between requests

    Returns:
        List of extraction results
    """
    from playwright.async_api import async_playwright

    total_chapters = len(chapters)

    # Check if we should resume
    start_chapter = 1
    results = []

    if os.path.exists(progress_file):
        with open(progress_file, 'r') as f:
            results = json.load(f)
            completed = [r['chapter'] for r in results if r.get('success')]
            if completed:
                start_chapter = max(completed) + 1
                print(f"Resuming from chapter {start_chapter}...")

    async with async_playwright() as p:
        print("=" * 80)
        print(f"{code_name} Full Code Extraction")
        print("=" * 80)
        print(f"Extracting all {total_chapters} chapters...")
        print()

        print("Launching browser...")
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        for chapter in chapters:
            if chapter['num'] < start_chapter:
                print(f"[{chapter['num']}/{total_chapters}] Skipping Chapter {chapter['num']} (already completed)")
                continue

            result = await extract_chapter(page, chapter, base_url, code_name, total_chapters, output_dir)
            results.append(result)

            # Save progress after each chapter
            with open(progress_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)

            # Be respectful - pause between requests
            if chapter['num'] < total_chapters:
                print(f"  Pausing {delay_seconds} seconds before next chapter...")
                await asyncio.sleep(delay_seconds)

        await browser.close()

        # Final summary
        print("\n" + "=" * 80)
        print("EXTRACTION COMPLETE")
        print("=" * 80)

        successful = [r for r in results if r.get('success')]
        failed = [r for r in results if not r.get('success')]

        print(f"\n✓ Successfully extracted: {len(successful)}/{total_chapters} chapters")
        if failed:
            print(f"✗ Failed: {len(failed)} chapters")
            for r in failed:
                print(f"  - Chapter {r['chapter']}: {r['title']}")

        total_chars = sum(r.get('length', 0) for r in successful)
        print(f"\nTotal content: {total_chars:,} characters")
        print(f"Results saved to: {progress_file}")
        print(f"Chapter files saved to: {output_dir}/")

    return results


def combine_chapters_to_markdown(
    chapter_files_dir: str,
    output_file: str,
    code_title: str,
    front_matter: str = ''
) -> None:
    """Combine extracted chapter files into a single markdown document.

    Args:
        chapter_files_dir: Directory containing chapter txt files
        output_file: Path for output markdown file
        code_title: Title for the document
        front_matter: Optional front matter to prepend
    """
    chapter_dir = Path(chapter_files_dir)
    chapter_files = sorted(chapter_dir.glob('chapter_*.txt'))

    if not chapter_files:
        raise FileNotFoundError(f"No chapter files found in {chapter_files_dir}")

    print(f"Combining {len(chapter_files)} chapters into {output_file}...")

    with open(output_file, 'w', encoding='utf-8') as out:
        # Write title
        out.write(f"# {code_title}\n\n")

        # Write optional front matter
        if front_matter:
            out.write(front_matter)
            out.write("\n\n---\n\n")

        # Write each chapter
        for chapter_file in chapter_files:
            print(f"  Adding {chapter_file.name}...")
            with open(chapter_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Convert to markdown format
            lines = content.split('\n')
            if len(lines) >= 2:
                # First line is chapter number, second is title
                chapter_num = lines[0].replace('CHAPTER ', '')
                chapter_title = lines[1]

                out.write(f"## CHAPTER {chapter_num}\n\n")
                out.write(f"### {chapter_title}\n\n")

                # Skip the header lines and separator
                content_start = 4 if len(lines) > 4 and lines[3].startswith('=') else 2
                chapter_content = '\n'.join(lines[content_start:])

                # Basic formatting cleanup
                chapter_content = chapter_content.strip()
                out.write(chapter_content)
                out.write("\n\n---\n\n")

    print(f"Combined document saved to: {output_file}")


def create_professional_template(
    code_name: str,
    code_full_name: str,
    edition_year: str,
    county_name: str = 'Cochise County',
    resolution_number: str = '21-15',
    effective_date: str = 'August 26, 2021'
) -> str:
    """Create front matter template for professional code document.

    Args:
        code_name: Short code name (e.g., 'IBC', 'IRC')
        code_full_name: Full code name (e.g., 'International Building Code')
        edition_year: Year of the code edition (e.g., '2015')
        county_name: County name for adoption
        resolution_number: Resolution number for adoption
        effective_date: Effective date of adoption

    Returns:
        Formatted front matter string
    """
    return f'''# {county_name} {code_name} {edition_year}
## {code_full_name} with Local Amendments

**Resolution {resolution_number} | Effective: {effective_date}**

---

## IMPORTANT NOTICE

This document is provided for reference purposes only. The official version of the building code and local amendments is maintained by the {county_name} Development Services Department.

**Disclaimer:** While every effort has been made to ensure accuracy, this document may contain errors or omissions. For official interpretation and enforcement matters, please contact the Building Safety Division.

---

## HOW TO USE THIS DOCUMENT

This document combines the base {code_full_name}, {edition_year} Edition, with {county_name} local amendments. Changes are marked as follows:

- **<del>Strikethrough text</del>** - Original text that has been deleted or replaced
- **<ins>Green text</ins>** - New text inserted by local amendment
- **[COCHISE COUNTY AMENDMENT #X]** - Amendment marker identifying the specific change

Look for these markers throughout the document to identify where local requirements differ from the base code.

---

## CONTACT INFORMATION

**{county_name} Development Services**
Building Safety Division
1415 Melody Lane, Building F
Bisbee, AZ 85603

**Building Official:** Paul Esparza
**Phone:** 520-432-9300
**Email:** pesparza@cochise.az.gov

---

'''
