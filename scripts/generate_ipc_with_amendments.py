#!/usr/bin/env python3
"""
Generate IPC document with Cochise County amendments applied inline.
"""

import json
import re
from pathlib import Path
from datetime import datetime


def load_data():
    """Load base code sections and structured amendments."""
    script_dir = Path(__file__).parent

    base_code_file = script_dir.parent / 'data' / 'ipc_sections.json'
    with open(base_code_file) as f:
        base_sections = json.load(f)

    amendments_file = script_dir.parent / 'data' / 'structured_amendments.json'
    with open(amendments_file) as f:
        amendments_data = json.load(f)

    return base_sections, amendments_data


def clean_base_text(text: str) -> str:
    """Clean up artifacts from extraction."""
    text = re.sub(r'^[A-Z\]]\s*\n+', '', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Remove "INSIGHTS" markers
    text = re.sub(r'\s*INSIGHTS\s*\(\d+\)', '', text)
    text = re.sub(r'\s*INSIGHTS\s*', '', text)
    return text.strip()


def apply_amendment(base_text: str, amendment: dict, include_base: bool = True) -> str:
    """Apply a single amendment to base text.

    Args:
        base_text: The original IPC section text
        amendment: The amendment dictionary
        include_base: Whether to include base text (False for subsequent amendments to same section)
    """
    operation = amendment.get('operation', 'manual_review')
    new_text = amendment.get('new_text', '')
    old_text = amendment.get('old_text', '')
    confidence = amendment.get('confidence', 0)
    amendment_num = amendment.get('amendment_number', '?')

    marker = f"""
> **COCHISE COUNTY AMENDMENT #{amendment_num}**
> Operation: `{operation}` | Confidence: {confidence:.0%}
"""

    if operation == 'replace':
        if include_base:
            result = f"""**ORIGINAL IPC TEXT:**
{base_text}

{marker}
**AMENDED TEXT (replaces above):**
{new_text}
"""
        else:
            result = f"""{marker}
**AMENDED TEXT (replaces above):**
{new_text}
"""
    elif operation in ['insert_after', 'insert_subsection']:
        if include_base:
            result = f"""{base_text}

{marker}
**ADDED BY AMENDMENT:**
{new_text}
"""
        else:
            result = f"""{marker}
**ADDED BY AMENDMENT:**
{new_text}
"""
    elif operation == 'modify_text':
        if old_text and new_text:
            if old_text in base_text:
                modified = base_text.replace(old_text, f"~~{old_text}~~ **{new_text}**")
                if include_base:
                    result = f"""{marker}
{modified}
"""
                else:
                    result = f"""{marker}
**TEXT MODIFICATION:**
- Find: `{old_text}`
- Replace with: `{new_text}`
"""
            else:
                if include_base:
                    result = f"""{base_text}

{marker}
**TEXT MODIFICATION:**
- Find: `{old_text}`
- Replace with: `{new_text}`
"""
                else:
                    result = f"""{marker}
**TEXT MODIFICATION:**
- Find: `{old_text}`
- Replace with: `{new_text}`
"""
        else:
            if include_base:
                result = f"""{base_text}

{marker}
{new_text}
"""
            else:
                result = f"""{marker}
{new_text}
"""
    elif operation == 'delete':
        if include_base:
            result = f"""{marker}
**SECTION DELETED BY AMENDMENT**

~~{base_text}~~
"""
        else:
            result = f"""{marker}
**SECTION DELETED BY AMENDMENT**
"""
    elif operation == 'delete_word':
        if old_text and old_text in base_text:
            modified = base_text.replace(old_text, f"~~{old_text}~~")
            if include_base:
                result = f"""{marker}
{modified}
"""
            else:
                result = f"""{marker}
**DELETE:** `{old_text}`
"""
        else:
            if include_base:
                result = f"""{base_text}

{marker}
**DELETE:** `{old_text}`
"""
            else:
                result = f"""{marker}
**DELETE:** `{old_text}`
"""
    elif operation == 'append':
        if include_base:
            result = f"""{base_text}

{marker}
**APPENDED TEXT:**
{new_text}
"""
        else:
            result = f"""{marker}
**APPENDED TEXT:**
{new_text}
"""
    elif operation == 'adopt':
        result = f"""{marker}
**ADOPTED:** {amendment.get('original_instruction', new_text)}
"""
    else:
        original_instruction = amendment.get('original_instruction', 'See original document')
        if include_base:
            result = f"""{base_text}

{marker}
**MANUAL REVIEW REQUIRED**

Original amendment instruction:
> {original_instruction}
"""
        else:
            result = f"""{marker}
**MANUAL REVIEW REQUIRED**

Original amendment instruction:
> {original_instruction}
"""

    return result


def generate_document():
    """Generate the complete IPC document with amendments."""
    base_sections, amendments_data = load_data()

    ipc_data = amendments_data.get('IPC', {})
    if not ipc_data:
        print("No IPC amendments found")
        return

    amendments = ipc_data.get('amendments', [])

    # Group amendments by section with deduplication
    amendments_by_section = {}
    for amendment in amendments:
        section = amendment.get('target_section', '')
        if section:
            if section not in amendments_by_section:
                amendments_by_section[section] = []

            # Check for duplicates (same operation, target, and text)
            is_duplicate = False
            for existing in amendments_by_section[section]:
                if (existing.get('operation') == amendment.get('operation') and
                    existing.get('new_text') == amendment.get('new_text') and
                    existing.get('old_text') == amendment.get('old_text')):
                    is_duplicate = True
                    break

            if not is_duplicate:
                amendments_by_section[section].append(amendment)

    # Build document
    doc_lines = [
        "# 2015 International Plumbing Code",
        "## with Cochise County Amendments Applied",
        "",
        f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*",
        "",
        "---",
        "",
        "## About This Document",
        "",
        "This document presents the 2015 International Plumbing Code sections amended by Cochise County Resolution 21-15.",
        "",
        "**Key Cochise County IPC Amendments:**",
        "- All urinals must be waterless (no water-using urinals permitted)",
        "- Lavatory faucets: max 3 GPM at 80 psi",
        "- Kitchen faucets: max 3 GPM at 80 psi",
        "- Showerheads: max 3 GPM",
        "- Water closets: max 1.6 gallons per flush",
        "- Pressure-reducing valves required for new single-family homes",
        "- Hot water on-demand: max 0.6 gallons before hot water reaches fixture",
        "",
        "---",
        "",
    ]

    # Organize sections by chapter
    chapter_sections = {}
    for section in sorted(amendments_by_section.keys()):
        # Extract chapter number
        match = re.match(r'([A-Z]?)(\d+)', section)
        if match:
            prefix = match.group(1)
            num = int(match.group(2))
            if num >= 100:
                chapter = num // 100
            else:
                chapter = num
            if prefix:
                chapter = f"{prefix}{chapter}"
            if chapter not in chapter_sections:
                chapter_sections[chapter] = []
            chapter_sections[chapter].append(section)

    chapter_names = {
        1: "Chapter 1: Scope and General Requirements",
        2: "Chapter 2: Definitions",
        3: "Chapter 3: General Regulations",
        4: "Chapter 4: Fixtures, Faucets and Fixture Fittings",
        5: "Chapter 5: Water Heaters",
        6: "Chapter 6: Water Supply and Distribution",
        7: "Chapter 7: Sanitary Drainage",
        9: "Chapter 9: Vents",
        10: "Chapter 10: Traps, Interceptors and Separators",
        11: "Chapter 11: Storm Drainage",
        12: "Chapter 12: Special Piping and Storage Systems",
        14: "Chapter 14: Referenced Standards",
        'C': "Appendix C: Gray Water Recycling Systems",
    }

    for chapter in sorted(chapter_sections.keys(), key=lambda x: (0 if str(x).isdigit() else 1, x)):
        chapter_name = chapter_names.get(chapter, f"Chapter {chapter}")
        doc_lines.append(f"## {chapter_name}")
        doc_lines.append("")

        for section_num in chapter_sections[chapter]:
            base_text = base_sections.get(section_num, f"[Base text for {section_num} not available - Chapter 1 extraction issue]")
            base_text = clean_base_text(base_text)

            section_amendments = amendments_by_section.get(section_num, [])

            doc_lines.append(f"### {section_num}")
            doc_lines.append("")

            if section_amendments:
                for i, amendment in enumerate(section_amendments):
                    # Only include base text for first amendment to avoid duplication
                    include_base = (i == 0)
                    amended_content = apply_amendment(base_text, amendment, include_base)
                    doc_lines.append(amended_content)
            else:
                doc_lines.append("*No amendment for this section*")
                doc_lines.append("")
                doc_lines.append(base_text)

            doc_lines.append("")
            doc_lines.append("---")
            doc_lines.append("")

    # Add summary
    doc_lines.extend([
        "## Amendment Application Summary",
        "",
        f"Total IPC amendments: {len(amendments)}",
        "",
        "**By Operation Type:**",
    ])

    by_operation = {}
    for amendment in amendments:
        op = amendment.get('operation', 'unknown')
        by_operation[op] = by_operation.get(op, 0) + 1

    for op, count in sorted(by_operation.items()):
        doc_lines.append(f"- {op}: {count}")

    high_confidence = len([a for a in amendments if a.get('confidence', 0) >= 0.75])
    doc_lines.append(f"\n**High confidence (>=75%):** {high_confidence}/{len(amendments)}")

    # Save
    script_dir = Path(__file__).parent
    output_file = script_dir.parent / 'output' / 'IPC_2015_Cochise_County_Amendments.md'

    with open(output_file, 'w') as f:
        f.write('\n'.join(doc_lines))

    print(f"Document generated: {output_file}")
    print(f"Total sections with amendments: {len(amendments_by_section)}")
    print(f"Total amendments applied: {len(amendments)}")


if __name__ == '__main__':
    generate_document()
