#!/usr/bin/env python3
"""
Apply parsed amendments to base code text.

This script takes structured amendments and applies them to base code sections,
generating output with visual markers showing what was amended.
"""

import json
import re
from pathlib import Path
from typing import Optional
from dataclasses import dataclass


@dataclass
class SectionContent:
    """Represents a code section with its content."""
    number: str
    title: str
    content: str
    subsections: dict  # nested subsections


def load_structured_amendments(file_path: Path) -> dict:
    """Load structured amendments from JSON file."""
    with open(file_path) as f:
        return json.load(f)


def create_amendment_marker(amendment: dict) -> str:
    """Create a visual marker for an amendment."""
    amendment_num = amendment.get('amendment_number', '?')
    operation = amendment.get('operation', 'unknown')
    confidence = amendment.get('confidence', 0)

    marker = f"""
---
**[COCHISE COUNTY AMENDMENT #{amendment_num}]**
*Operation: {operation} | Confidence: {confidence:.0%}*

"""
    return marker


def create_amendment_footer() -> str:
    """Create footer marker for amendment block."""
    return """
---

"""


def apply_replace_amendment(base_text: str, amendment: dict) -> str:
    """Replace entire section content."""
    new_text = amendment.get('new_text', '')
    marker = create_amendment_marker(amendment)
    footer = create_amendment_footer()

    # Wrap the new text with amendment markers
    return f"{marker}{new_text}{footer}"


def apply_insert_after_amendment(base_text: str, amendment: dict) -> str:
    """Insert text after existing content."""
    new_text = amendment.get('new_text', '')
    marker = create_amendment_marker(amendment)
    footer = create_amendment_footer()

    # Keep original text, add amendment after
    return f"{base_text}\n\n{marker}**[ADDED BY AMENDMENT]**\n\n{new_text}{footer}"


def apply_modify_text_amendment(base_text: str, amendment: dict) -> str:
    """Modify specific text within section."""
    old_text = amendment.get('old_text', '')
    new_text = amendment.get('new_text', '')
    marker = create_amendment_marker(amendment)

    if old_text and new_text and old_text in base_text:
        # Show what was changed
        modified = base_text.replace(old_text, f"**~~{old_text}~~ → {new_text}**")
        return f"{marker}{modified}"
    else:
        # Can't find text to modify
        return f"{marker}**[TEXT MODIFICATION]**\n\nOriginal: {old_text}\nNew: {new_text}\n\n{base_text}"


def apply_delete_amendment(base_text: str, amendment: dict) -> str:
    """Delete entire section."""
    marker = create_amendment_marker(amendment)

    return f"""{marker}**[SECTION DELETED]**

~~{base_text}~~

*This section has been deleted by Cochise County.*
"""


def apply_append_amendment(base_text: str, amendment: dict) -> str:
    """Append text to end of section."""
    new_text = amendment.get('new_text', '')
    marker = create_amendment_marker(amendment)

    return f"""{base_text}

{marker}**[APPENDED TEXT]**

{new_text}
"""


def apply_delete_word_amendment(base_text: str, amendment: dict) -> str:
    """Delete specific word/phrase from section."""
    old_text = amendment.get('old_text', '')
    marker = create_amendment_marker(amendment)

    if old_text and old_text in base_text:
        modified = base_text.replace(old_text, f"~~{old_text}~~")
        return f"{marker}{modified}"
    else:
        return f"{marker}**[WORD DELETION]** Delete: '{old_text}'\n\n{base_text}"


def apply_single_amendment(base_text: str, amendment: dict) -> str:
    """Apply a single amendment to base text."""
    operation = amendment.get('operation', 'manual_review')

    if operation == 'replace':
        return apply_replace_amendment(base_text, amendment)
    elif operation == 'insert_after':
        return apply_insert_after_amendment(base_text, amendment)
    elif operation == 'insert_subsection':
        return apply_insert_after_amendment(base_text, amendment)  # Similar handling
    elif operation == 'modify_text':
        return apply_modify_text_amendment(base_text, amendment)
    elif operation == 'delete':
        return apply_delete_amendment(base_text, amendment)
    elif operation == 'delete_word':
        return apply_delete_word_amendment(base_text, amendment)
    elif operation == 'append':
        return apply_append_amendment(base_text, amendment)
    elif operation == 'retitle':
        # Retitle is special - would need to modify header
        marker = create_amendment_marker(amendment)
        new_title = amendment.get('target_title', '[NEW TITLE]')
        return f"{marker}**[SECTION RETITLED TO: {new_title}]**\n\n{base_text}"
    else:
        # manual_review or unknown
        marker = create_amendment_marker(amendment)
        original = amendment.get('original_instruction', 'See original document')
        return f"{marker}**[MANUAL REVIEW REQUIRED]**\n\nOriginal instruction:\n> {original}\n\n{base_text}"


def generate_sample_output():
    """Generate sample output showing how amendments would appear."""
    script_dir = Path(__file__).parent
    amendments_file = script_dir.parent / 'data' / 'structured_amendments.json'
    output_file = script_dir.parent / 'output' / 'sample_amended_sections.md'

    data = load_structured_amendments(amendments_file)

    # Focus on IRC amendments as they're most clearly defined
    irc_data = data.get('IRC', {})
    if not irc_data:
        print("No IRC amendments found")
        return

    amendments = irc_data.get('amendments', [])

    # Generate sample markdown showing amendments
    output_lines = [
        "# Sample IRC Amendments Applied",
        "",
        "This document demonstrates how Cochise County amendments would appear",
        "when applied to the 2015 International Residential Code.",
        "",
        "---",
        "",
    ]

    # Sample base text for sections (placeholder)
    sample_base_texts = {
        'R101.1': 'These regulations shall be known as the International Residential Code for One- and Two-Family Dwellings, hereinafter referred to as "this code."',
        'R103.1': "The [DEPARTMENT NAME] is hereby authorized to enforce all the provisions of this code.",
        'R105.2': """Building:
1. One-story detached accessory structures, provided that the floor area does not exceed 200 square feet.
2. Fences not over 7 feet (2134 mm) high.
3. Retaining walls...
5. Sidewalks and driveways.
6. Painting, papering, tiling, carpeting, cabinets, counter tops and similar finish work.
10. Decks not exceeding 200 square feet in area...""",
        'R108.3': "Building permit valuations shall include total value of the work...",
        'R302.6': "Dwelling units in two-family dwellings shall be separated from each other by wall and floor assemblies having not less than a 1-hour fire-resistance rating when tested in accordance with ASTM E 119 or UL 263.",
        'R314.6': "Smoke alarms shall receive their primary power from the building wiring provided that such wiring is served from a commercial source and shall be equipped with a battery backup.",
        'R606.11': "Masonry in other than Seismic Design Category A or B and in regions where wind speed does not exceed 110 miles per hour shall be permitted to be constructed in accordance with this section or in accordance with the requirements of Section R606.12.",
        'E3601.6.2': "Service equipment shall be installed either inside or outside of the building or structure served...",
        'E3602.1': "For one-family dwellings, the service disconnecting means shall have a rating of not less than 100 amperes.",
        'E3608.1': "Grounding electrode systems for the premises wiring system shall be installed in accordance with this section.",
    }

    for amendment in amendments[:10]:  # Show first 10
        section = amendment.get('target_section', 'Unknown')
        base_text = sample_base_texts.get(section, f"[Base text for {section} not available]")

        output_lines.append(f"## Section {section}")
        output_lines.append("")

        # Apply the amendment
        amended_text = apply_single_amendment(base_text, amendment)
        output_lines.append(amended_text)
        output_lines.append("")

    # Write output
    output_dir = script_dir.parent / 'output'
    output_dir.mkdir(exist_ok=True)

    with open(output_file, 'w') as f:
        f.write('\n'.join(output_lines))

    print(f"Sample output written to: {output_file}")

    # Also print statistics
    print("\nAmendment Application Statistics:")
    print("=" * 50)

    by_operation = {}
    for amendment in amendments:
        op = amendment.get('operation', 'unknown')
        by_operation[op] = by_operation.get(op, 0) + 1

    for op, count in sorted(by_operation.items()):
        print(f"  {op}: {count}")

    high_confidence = len([a for a in amendments if a.get('confidence', 0) >= 0.75])
    print(f"\nHigh confidence (>=75%): {high_confidence}/{len(amendments)}")


def main():
    """Main function."""
    print("Amendment Application Engine")
    print("=" * 50)

    generate_sample_output()

    print("\nNote: For full application, base code text needs to be extracted")
    print("from ICC Digital Codes or provided manually.")


if __name__ == '__main__':
    main()
