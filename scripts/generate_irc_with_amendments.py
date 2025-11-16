#!/usr/bin/env python3
"""
Generate IRC document with Cochise County amendments applied inline.

This combines the extracted base IRC text with structured amendments,
creating a comprehensive document that shows:
- Original base code text
- Amendment markers with operation type and confidence
- Modified text with visual indicators
"""

import json
import re
from pathlib import Path
from datetime import datetime


def load_data():
    """Load base code sections and structured amendments."""
    script_dir = Path(__file__).parent

    # Load extracted base code
    base_code_file = script_dir.parent / 'data' / 'irc_sections.json'
    with open(base_code_file) as f:
        base_sections = json.load(f)

    # Load structured amendments
    amendments_file = script_dir.parent / 'data' / 'structured_amendments.json'
    with open(amendments_file) as f:
        amendments_data = json.load(f)

    return base_sections, amendments_data


def clean_base_text(text: str) -> str:
    """Clean up artifacts from extraction."""
    # Remove leading single characters and newlines
    text = re.sub(r'^[A-Z\]]\s*\n+', '', text)
    # Clean up multiple newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def format_section_header(section_num: str, base_text: str) -> str:
    """Extract and format section header."""
    lines = base_text.strip().split('\n')
    if lines:
        first_line = lines[0]
        # Check if first line contains section number and title
        if section_num in first_line:
            return first_line
    return f"Section {section_num}"


def apply_amendment(base_text: str, amendment: dict) -> str:
    """Apply a single amendment to base text and return formatted result."""
    operation = amendment.get('operation', 'manual_review')
    new_text = amendment.get('new_text', '')
    old_text = amendment.get('old_text', '')
    confidence = amendment.get('confidence', 0)
    amendment_num = amendment.get('amendment_number', '?')

    # Create amendment marker
    marker = f"""
> **COCHISE COUNTY AMENDMENT #{amendment_num}**
> Operation: `{operation}` | Confidence: {confidence:.0%}
"""

    if operation == 'replace':
        # Full section replacement
        result = f"""**ORIGINAL IRC TEXT:**
{base_text}

{marker}
**AMENDED TEXT (replaces above):**
{new_text}
"""
    elif operation == 'insert_after':
        result = f"""{base_text}

{marker}
**ADDED BY AMENDMENT:**
{new_text}
"""
    elif operation == 'insert_subsection':
        result = f"""{base_text}

{marker}
**NEW SUBSECTION ADDED:**
{new_text}
"""
    elif operation == 'modify_text':
        if old_text and new_text:
            # Show the modification inline if possible
            if old_text in base_text:
                modified = base_text.replace(old_text, f"~~{old_text}~~ **{new_text}**")
                result = f"""{marker}
{modified}
"""
            else:
                result = f"""{base_text}

{marker}
**TEXT MODIFICATION:**
- Find: `{old_text}`
- Replace with: `{new_text}`
"""
        else:
            result = f"""{base_text}

{marker}
{new_text}
"""
    elif operation == 'delete':
        result = f"""{marker}
**SECTION DELETED BY AMENDMENT**

~~{base_text}~~
"""
    elif operation == 'delete_word':
        if old_text and old_text in base_text:
            modified = base_text.replace(old_text, f"~~{old_text}~~")
            result = f"""{marker}
{modified}
"""
        else:
            result = f"""{base_text}

{marker}
**DELETE:** `{old_text}`
"""
    elif operation == 'append':
        result = f"""{base_text}

{marker}
**APPENDED TEXT:**
{new_text}
"""
    elif operation == 'retitle':
        new_title = amendment.get('target_title', amendment.get('new_text', ''))
        result = f"""{marker}
**SECTION RETITLED TO:** {new_title}

{base_text}
"""
    elif operation == 'adopt':
        # For appendix adoptions
        result = f"""{marker}
**ADOPTED:** {amendment.get('original_instruction', new_text)}
"""
    else:
        # Manual review required
        original_instruction = amendment.get('original_instruction', 'See original document')
        result = f"""{base_text}

{marker}
**MANUAL REVIEW REQUIRED**

Original amendment instruction:
> {original_instruction}
"""

    return result


def generate_document():
    """Generate the complete IRC document with amendments."""
    base_sections, amendments_data = load_data()

    # Get IRC amendments
    irc_data = amendments_data.get('IRC', {})
    if not irc_data:
        print("No IRC amendments found")
        return

    amendments = irc_data.get('amendments', [])

    # Group amendments by section
    amendments_by_section = {}
    for amendment in amendments:
        section = amendment.get('target_section', '')
        if section:
            if section not in amendments_by_section:
                amendments_by_section[section] = []
            amendments_by_section[section].append(amendment)

    # Build document
    doc_lines = [
        "# 2015 International Residential Code",
        "## with Cochise County Amendments Applied",
        "",
        f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*",
        "",
        "---",
        "",
        "## About This Document",
        "",
        "This document presents the 2015 International Residential Code sections that are amended by Cochise County Resolution 21-15. ",
        "Each section shows:",
        "- The original IRC base code text (extracted from ICC Digital Codes)",
        "- The Cochise County amendment applied with visual markers",
        "- Operation type and confidence level for automated parsing",
        "",
        "**Legend:**",
        "- `replace` - Section text is completely replaced",
        "- `insert_after` - Text is added after the existing section",
        "- `insert_subsection` - A new subsection is added",
        "- `modify_text` - Specific text within the section is changed",
        "- `delete` - Section is deleted",
        "- `manual_review` - Amendment requires manual interpretation",
        "",
        "---",
        "",
        "## Chapter 1: Scope and Administration",
        "",
    ]

    # Process sections in order
    chapter_sections = {
        1: ['R101.1', 'R103.1', 'R105.2', 'R108.3'],
        3: ['R301.2', 'R302.6', 'R314.6'],
        6: ['R606.11', 'R606.12.2.3.3'],
        36: ['E3601.6.2', 'E3602.1', 'E3608.1'],
        39: ['E3901.2.2', 'E3901.10'],
        40: ['E4003.12'],
    }

    chapter_names = {
        1: "Chapter 1: Scope and Administration",
        3: "Chapter 3: Building Planning",
        6: "Chapter 6: Wall Construction",
        36: "Chapter 36: Services (Part VIII - Electrical)",
        39: "Chapter 39: Power and Lighting Distribution",
        40: "Chapter 40: Devices and Luminaires",
    }

    current_chapter = 1

    for chapter_num in sorted(chapter_sections.keys()):
        if chapter_num != current_chapter:
            doc_lines.append(f"## {chapter_names[chapter_num]}")
            doc_lines.append("")
            current_chapter = chapter_num

        for section_num in chapter_sections[chapter_num]:
            # Get base text
            base_text = base_sections.get(section_num, f"[Base text for {section_num} not available]")
            base_text = clean_base_text(base_text)

            # Check for amendments
            section_amendments = amendments_by_section.get(section_num, [])

            doc_lines.append(f"### {section_num}")
            doc_lines.append("")

            if section_amendments:
                # Apply each amendment
                for amendment in section_amendments:
                    amended_content = apply_amendment(base_text, amendment)
                    doc_lines.append(amended_content)
            else:
                # No amendment - show base text only
                doc_lines.append("*No Cochise County amendment for this section*")
                doc_lines.append("")
                doc_lines.append(base_text)

            doc_lines.append("")
            doc_lines.append("---")
            doc_lines.append("")

    # Add summary statistics
    doc_lines.extend([
        "## Amendment Application Summary",
        "",
        f"Total IRC amendments: {len(amendments)}",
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

    # Save document
    script_dir = Path(__file__).parent
    output_file = script_dir.parent / 'output' / 'IRC_2015_Cochise_County_Amendments.md'

    with open(output_file, 'w') as f:
        f.write('\n'.join(doc_lines))

    print(f"Document generated: {output_file}")
    print(f"Total sections: {len(base_sections)}")
    print(f"Sections with amendments: {len(amendments_by_section)}")
    print(f"Total amendments applied: {len(amendments)}")


if __name__ == '__main__':
    generate_document()
