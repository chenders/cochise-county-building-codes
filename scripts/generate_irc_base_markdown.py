#!/usr/bin/env python3
"""
Generate base IRC Professional markdown document from extracted JSON data.

This creates the source markdown file that amendments will be applied to.
The format mirrors the IBC Professional markdown document structure.
"""

import json
from pathlib import Path
from datetime import datetime


def load_sections():
    """Load extracted IRC sections from JSON."""
    script_dir = Path(__file__).parent
    sections_file = script_dir.parent / 'data' / 'irc_sections.json'

    with open(sections_file) as f:
        return json.load(f)


def clean_section_text(text: str) -> str:
    """Clean up artifacts from extraction."""
    # Remove leading single characters followed by newlines (extraction artifacts)
    lines = text.strip().split('\n')
    if lines and len(lines[0]) <= 2 and lines[0].strip() in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ]':
        lines = lines[1:]

    text = '\n'.join(lines)

    # Remove INSIGHTS markers
    text = text.replace('INSIGHTS', '')
    text = text.replace('INSIGHTS (1)', '')

    # Clean up multiple newlines
    while '\n\n\n' in text:
        text = text.replace('\n\n\n', '\n\n')

    return text.strip()


def get_section_title(section_num: str, text: str) -> str:
    """Extract the title from section text."""
    lines = text.strip().split('\n')
    for line in lines[:3]:  # Check first few lines
        if section_num in line:
            # Extract title part (after section number)
            parts = line.split('.', maxsplit=1)
            if len(parts) > 1:
                # Try to find the title word
                remaining = parts[1].strip()
                # Look for pattern like "1 Title" or just the title
                words = remaining.split()
                if words:
                    # Return just the key word/phrase
                    return ' '.join(words[:3])  # First few words
    return "Section"


def organize_sections_by_chapter(sections: dict) -> dict:
    """Organize sections by their chapter based on numbering."""
    chapters = {}

    for section_num, text in sections.items():
        # Determine chapter based on prefix
        if section_num.startswith('R1'):
            if section_num.startswith('R10'):
                chapter = 1
            elif section_num.startswith('R11'):
                chapter = 11
            else:
                chapter = 1
        elif section_num.startswith('R2'):
            chapter = 2
        elif section_num.startswith('R3'):
            if section_num.startswith('R30'):
                chapter = 3
            elif section_num.startswith('R31'):
                chapter = 3
            else:
                chapter = 3
        elif section_num.startswith('R6'):
            chapter = 6
        elif section_num.startswith('E36'):
            chapter = 36
        elif section_num.startswith('E39'):
            chapter = 39
        elif section_num.startswith('E40'):
            chapter = 40
        else:
            # Default grouping
            chapter = 0

        if chapter not in chapters:
            chapters[chapter] = {}
        chapters[chapter][section_num] = text

    return chapters


def generate_markdown():
    """Generate the complete IRC base markdown document."""
    sections = load_sections()

    # Chapter names for IRC
    chapter_names = {
        0: "Other Sections",
        1: "CHAPTER 1 - SCOPE AND ADMINISTRATION",
        2: "CHAPTER 2 - DEFINITIONS",
        3: "CHAPTER 3 - BUILDING PLANNING",
        6: "CHAPTER 6 - WALL CONSTRUCTION",
        11: "CHAPTER 11 - ENERGY EFFICIENCY",
        36: "CHAPTER 36 - SERVICES (Part VIII - Electrical)",
        39: "CHAPTER 39 - POWER AND LIGHTING DISTRIBUTION",
        40: "CHAPTER 40 - DEVICES AND LUMINAIRES",
    }

    # Build document
    doc_lines = [
        "# 2015 International Residential Code",
        "",
        "## Cochise County, Arizona - Professional Reference Edition",
        "",
        f"*Base Code Document - Generated: {datetime.now().strftime('%Y-%m-%d')}*",
        "",
        "---",
        "",
        "## LEGAL NOTICE",
        "",
        "This document contains excerpts from the 2015 International Residential Code (IRC), "
        "copyright International Code Council, Inc. This compilation is for educational and "
        "reference purposes only. For official code requirements, consult the complete published code.",
        "",
        "**Cochise County Development Services**  ",
        "1415 Melody Lane, Building F  ",
        "Bisbee, AZ 85603  ",
        "(520) 432-9300",
        "",
        "---",
        "",
    ]

    # Organize sections by chapter
    chapters = organize_sections_by_chapter(sections)

    # Generate content for each chapter
    for chapter_num in sorted(chapters.keys()):
        if chapter_num == 0:
            continue  # Skip uncategorized sections for now

        chapter_title = chapter_names.get(chapter_num, f"CHAPTER {chapter_num}")

        doc_lines.append(f"## {chapter_title}")
        doc_lines.append("")

        # Sort sections within chapter
        chapter_sections = chapters[chapter_num]
        sorted_sections = sorted(chapter_sections.keys(),
                                 key=lambda x: [int(n) if n.isdigit() else n for n in x.replace('R', '').replace('E', '').replace('(', '.').replace(')', '').split('.')])

        for section_num in sorted_sections:
            text = clean_section_text(chapter_sections[section_num])

            doc_lines.append(f"### {section_num}")
            doc_lines.append("")
            doc_lines.append(text)
            doc_lines.append("")
            doc_lines.append("---")
            doc_lines.append("")

    # Add footer
    doc_lines.extend([
        "## END OF DOCUMENT",
        "",
        "This document contains base IRC sections that are subject to Cochise County amendments.",
        "See Resolution 21-15 for complete amendment details.",
        "",
        f"Document generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
    ])

    # Save document
    script_dir = Path(__file__).parent
    output_dir = script_dir.parent / 'src' / 'markdown'
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / 'Cochise_County_Building_Code_2015_IRC_Professional.md'

    with open(output_file, 'w') as f:
        f.write('\n'.join(doc_lines))

    print(f"Generated base IRC markdown: {output_file}")
    print(f"Total sections: {len(sections)}")
    print(f"Document size: {len(''.join(doc_lines)):,} characters")

    # List sections by chapter for reference
    print("\nSections by chapter:")
    for chapter_num in sorted(chapters.keys()):
        if chapter_num == 0:
            continue
        section_list = sorted(chapters[chapter_num].keys())
        print(f"  Chapter {chapter_num}: {', '.join(section_list)}")


if __name__ == '__main__':
    generate_markdown()
