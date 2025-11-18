#!/usr/bin/env python3
"""
Compile extracted IRC chapters into a single Markdown document.

This script takes the plain text chapter files extracted from ICC Digital Codes
and converts them into a properly formatted Markdown document suitable for
amendment application.
"""

import re
from pathlib import Path
from datetime import datetime

# IRC chapter information with parts
CHAPTERS = [
    # Part I - Administrative
    {'num': 1, 'title': 'Scope and Administration', 'part': 'Part I - Administrative'},

    # Part II - Definitions
    {'num': 2, 'title': 'Definitions', 'part': 'Part II - Definitions'},

    # Part III - Building Planning and Construction
    {'num': 3, 'title': 'Building Planning', 'part': 'Part III - Building Planning and Construction'},
    {'num': 4, 'title': 'Foundations', 'part': 'Part III - Building Planning and Construction'},
    {'num': 5, 'title': 'Floors', 'part': 'Part III - Building Planning and Construction'},
    {'num': 6, 'title': 'Wall Construction', 'part': 'Part III - Building Planning and Construction'},
    {'num': 7, 'title': 'Wall Covering', 'part': 'Part III - Building Planning and Construction'},
    {'num': 8, 'title': 'Roof-Ceiling Construction', 'part': 'Part III - Building Planning and Construction'},
    {'num': 9, 'title': 'Roof Assemblies', 'part': 'Part III - Building Planning and Construction'},
    {'num': 10, 'title': 'Chimneys and Fireplaces', 'part': 'Part III - Building Planning and Construction'},

    # Part IV - Energy Conservation
    {'num': 11, 'title': 'Energy Efficiency', 'part': 'Part IV - Energy Conservation'},

    # Part V - Mechanical
    {'num': 12, 'title': 'Mechanical Administration', 'part': 'Part V - Mechanical'},
    {'num': 13, 'title': 'General Mechanical System Requirements', 'part': 'Part V - Mechanical'},
    {'num': 14, 'title': 'Heating and Cooling Equipment', 'part': 'Part V - Mechanical'},
    {'num': 15, 'title': 'Exhaust Systems', 'part': 'Part V - Mechanical'},
    {'num': 16, 'title': 'Duct Systems', 'part': 'Part V - Mechanical'},
    {'num': 17, 'title': 'Combustion Air', 'part': 'Part V - Mechanical'},
    {'num': 18, 'title': 'Chimneys and Vents', 'part': 'Part V - Mechanical'},
    {'num': 19, 'title': 'Special Fuel-Burning Equipment', 'part': 'Part V - Mechanical'},
    {'num': 20, 'title': 'Boilers and Water Heaters', 'part': 'Part V - Mechanical'},
    {'num': 21, 'title': 'Hydronic Piping', 'part': 'Part V - Mechanical'},
    {'num': 22, 'title': 'Special Piping and Storage Systems', 'part': 'Part V - Mechanical'},
    {'num': 23, 'title': 'Solar Thermal Energy Systems', 'part': 'Part V - Mechanical'},

    # Part VI - Fuel Gas
    {'num': 24, 'title': 'Fuel Gas', 'part': 'Part VI - Fuel Gas'},

    # Part VII - Plumbing
    {'num': 25, 'title': 'Plumbing Administration', 'part': 'Part VII - Plumbing'},
    {'num': 26, 'title': 'General Plumbing Requirements', 'part': 'Part VII - Plumbing'},
    {'num': 27, 'title': 'Plumbing Fixtures', 'part': 'Part VII - Plumbing'},
    {'num': 28, 'title': 'Water Heaters', 'part': 'Part VII - Plumbing'},
    {'num': 29, 'title': 'Water Supply and Distribution', 'part': 'Part VII - Plumbing'},
    {'num': 30, 'title': 'Sanitary Drainage', 'part': 'Part VII - Plumbing'},
    {'num': 31, 'title': 'Vents', 'part': 'Part VII - Plumbing'},
    {'num': 32, 'title': 'Traps', 'part': 'Part VII - Plumbing'},
    {'num': 33, 'title': 'Storm Drainage', 'part': 'Part VII - Plumbing'},

    # Part VIII - Electrical
    {'num': 34, 'title': 'General Requirements', 'part': 'Part VIII - Electrical'},
    {'num': 35, 'title': 'Electrical Definitions', 'part': 'Part VIII - Electrical'},
    {'num': 36, 'title': 'Services', 'part': 'Part VIII - Electrical'},
    {'num': 37, 'title': 'Branch Circuit and Feeder Requirements', 'part': 'Part VIII - Electrical'},
    {'num': 38, 'title': 'Wiring Methods', 'part': 'Part VIII - Electrical'},
    {'num': 39, 'title': 'Power and Lighting Distribution', 'part': 'Part VIII - Electrical'},
    {'num': 40, 'title': 'Devices and Luminaires', 'part': 'Part VIII - Electrical'},
    {'num': 41, 'title': 'Appliance Installation', 'part': 'Part VIII - Electrical'},
    {'num': 42, 'title': 'Swimming Pools', 'part': 'Part VIII - Electrical'},
    {'num': 43, 'title': 'Class 2 Remote-Control, Signaling and Power-Limited Circuits', 'part': 'Part VIII - Electrical'},
    {'num': 44, 'title': 'Referenced Standards', 'part': 'Part VIII - Electrical'},
]


def clean_chapter_text(text: str) -> str:
    """Clean up extraction artifacts from chapter text."""
    # Remove ICC banner/metadata lines
    lines = text.split('\n')
    cleaned_lines = []
    skip_patterns = [
        'Codes / I-Codes / 2015',
        'You are viewing a Historical version',
        'Do you want to view the most recent version?',
        'Yes',
        'No, Dismiss',
        '================',
    ]

    for line in lines:
        skip = False
        for pattern in skip_patterns:
            if pattern in line:
                skip = True
                break
        if not skip:
            cleaned_lines.append(line)

    text = '\n'.join(cleaned_lines)

    # Remove INSIGHTS markers
    text = re.sub(r'\s*INSIGHTS\s*\(\d+\)\s*', '', text)
    text = re.sub(r'\s*INSIGHTS\s*', '', text)

    # Clean up multiple blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


def convert_to_markdown(text: str, chapter_num: int) -> str:
    """Convert plain text chapter to markdown format."""
    lines = text.split('\n')
    md_lines = []

    # Skip the chapter header (already processed)
    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Skip chapter title lines at the start
        if line.upper().startswith('CHAPTER') or line.upper() in ['SCOPE AND ADMINISTRATION', 'DEFINITIONS']:
            i += 1
            continue

        # Detect PART headers (handle both "PART 1—..." and "PART1—...")
        part_match = re.match(r'^PART\s*(\d+)\s*[—\-]\s*(.+)$', line)
        if part_match:
            part_num = part_match.group(1)
            part_title = part_match.group(2)
            md_lines.append(f'\n#### PART {part_num}—{part_title}\n')
            i += 1
            continue

        # Detect SECTION headers (handle both "SECTION R101" and "SECTIONR101")
        section_match = re.match(r'^SECTION\s*([RE]\d+)$', line)
        if section_match:
            section_num = section_match.group(1)
            md_lines.append(f'\n**SECTION {section_num}**\n')
            i += 1
            continue

        # Detect section numbers (R101.1, E3601.6.2, etc.)
        # Pattern: R or E followed by digits, optional subsections
        section_number_match = re.match(r'^([RE]\d+(?:\.\d+)+)(?:\s+(.*))?$', line)
        if section_number_match:
            sec_num = section_number_match.group(1)
            title_part = section_number_match.group(2) or ''

            # This is a section header - format as ### heading
            if title_part:
                # Check if title ends with period and text runs together
                # e.g., "R101.2 Scope.The provisions..." -> "R101.2 Scope.\n\nThe provisions..."
                if '.' in title_part:
                    parts = title_part.split('.', 1)
                    if len(parts) == 2 and parts[1] and parts[1][0].isupper():
                        # Title has period followed by capital letter (sentence start)
                        md_lines.append(f'\n### {sec_num} {parts[0]}.\n')
                        md_lines.append('')
                        md_lines.append(parts[1])
                        i += 1
                        continue
                md_lines.append(f'\n### {sec_num} {title_part}\n')
            else:
                # Title might be on next line
                if i + 1 < len(lines) and lines[i + 1].strip():
                    next_line = lines[i + 1].strip()
                    # Check if next line looks like a title (not a paragraph)
                    if len(next_line) < 100 and not next_line[0].islower():
                        md_lines.append(f'\n### {sec_num} {next_line}\n')
                        i += 2
                        continue
                md_lines.append(f'\n### {sec_num}\n')
            i += 1
            continue

        # Regular content line
        if line:
            md_lines.append(line)
        else:
            md_lines.append('')
        i += 1

    return '\n'.join(md_lines)


def compile_markdown():
    """Compile all IRC chapters into a single markdown document."""
    script_dir = Path(__file__).parent
    chapters_dir = script_dir / 'irc_chapters'

    # Document header
    doc_lines = [
        '# 2015 International Residential Code',
        '',
        '## Cochise County, Arizona - Professional Reference Edition',
        '',
        f'*Base Code Document - Generated: {datetime.now().strftime("%Y-%m-%d")}*',
        '',
        '---',
        '',
        '## LEGAL NOTICE',
        '',
        'This document contains excerpts from the 2015 International Residential Code (IRC), '
        'copyright International Code Council, Inc. This compilation is for educational and '
        'reference purposes only. For official code requirements, consult the complete published code.',
        '',
        '**Cochise County Development Services**  ',
        '1415 Melody Lane, Building F  ',
        'Bisbee, AZ 85603  ',
        '(520) 432-9300',
        '',
        '---',
        '',
    ]

    current_part = None
    total_chars = 0

    for chapter in CHAPTERS:
        chapter_file = chapters_dir / f'chapter_{chapter["num"]:02d}.txt'

        if not chapter_file.exists():
            print(f'Warning: Chapter {chapter["num"]} file not found')
            continue

        # Add part header if new part
        if chapter['part'] != current_part:
            current_part = chapter['part']
            doc_lines.extend([
                f'## {current_part.upper()}',
                '',
            ])

        # Read and process chapter
        with open(chapter_file, 'r') as f:
            chapter_text = f.read()

        total_chars += len(chapter_text)

        # Clean and convert to markdown
        cleaned = clean_chapter_text(chapter_text)
        markdown = convert_to_markdown(cleaned, chapter['num'])

        # Add chapter header
        doc_lines.extend([
            f'## CHAPTER {chapter["num"]} - {chapter["title"].upper()}',
            '',
            markdown,
            '',
            '---',
            '',
        ])

        print(f'Processed Chapter {chapter["num"]}: {chapter["title"]} ({len(chapter_text):,} chars)')

    # Add footer
    doc_lines.extend([
        '## END OF DOCUMENT',
        '',
        'This document contains the complete 2015 International Residential Code as adopted by Cochise County.',
        'See Resolution 21-15 for local amendment details.',
        '',
        f'Document generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
        '',
    ])

    # Write output
    output_dir = script_dir.parent / 'src' / 'markdown'
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / 'Cochise_County_Building_Code_2015_IRC_Professional.md'

    full_doc = '\n'.join(doc_lines)

    with open(output_file, 'w') as f:
        f.write(full_doc)

    print(f'\n=== COMPILATION COMPLETE ===')
    print(f'Total source content: {total_chars:,} characters')
    print(f'Final document size: {len(full_doc):,} characters')
    print(f'Output file: {output_file}')

    # Count sections
    section_count = len(re.findall(r'^### [RE]\d+', full_doc, re.MULTILINE))
    print(f'Total sections: {section_count}')


if __name__ == '__main__':
    compile_markdown()
