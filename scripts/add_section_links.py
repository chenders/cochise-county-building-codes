#!/usr/bin/env python3
"""
Add cross-reference links to section references in building code documents.

This script:
1. Scans markdown files for section definitions (e.g., "SECTION R311", "R311.1 Title")
2. Adds HTML anchor IDs to section definitions
3. Converts references like "Section R311" to clickable links
"""

import re
import sys
from pathlib import Path


def extract_section_ids(content: str) -> set[str]:
    """Extract all section IDs defined in the document.

    Looks for patterns like:
    - "SECTION R311" (IRC format)
    - "R311.1 Title" (IRC format)
    - "[A]101.2 Scope." (IBC format with brackets)
    - "SECTION 101" (IBC format)
    - "Table R301.2(1)"

    Returns:
        Set of section IDs (lowercase) that exist in the document
    """
    section_ids = set()

    # Match "SECTION RXXX" headers (IRC) or "SECTION 101" (IBC)
    for match in re.finditer(r'^SECTION\s+([GREMPT]?\d+)', content, re.MULTILINE):
        section_ids.add(match.group(1).lower())

    # Match subsection definitions like "R311.1 Title" or "R311.7.10.1 Details" (IRC)
    # These appear at the start of a line
    for match in re.finditer(r'^([GREMPT]\d+(?:\.\d+)+)', content, re.MULTILINE):
        section_id = match.group(1).lower()
        section_ids.add(section_id)
        # Also add the parent sections
        parts = section_id.split('.')
        for i in range(1, len(parts)):
            parent_id = '.'.join(parts[:i])
            section_ids.add(parent_id)

    # Match IBC format with brackets like "[A]101.2 Scope." or "[F]903.1"
    # The letter in brackets is a chapter designation
    for match in re.finditer(r'^\[([A-Z])\](\d+(?:\.\d+)+)', content, re.MULTILINE):
        chapter_prefix = match.group(1).lower()
        section_num = match.group(2).lower()
        section_id = f"{chapter_prefix}{section_num}"
        section_ids.add(section_id)
        # Also add the parent sections
        parts = section_num.split('.')
        for i in range(1, len(parts)):
            parent_id = f"{chapter_prefix}{'.'.join(parts[:i])}"
            section_ids.add(parent_id)

    # Match plain IBC numeric sections like "101.2 Scope." at start of line
    for match in re.finditer(r'^(\d+(?:\.\d+)+)\s+\w', content, re.MULTILINE):
        section_id = match.group(1).lower()
        section_ids.add(section_id)
        # Also add parent sections
        parts = section_id.split('.')
        for i in range(1, len(parts)):
            parent_id = '.'.join(parts[:i])
            section_ids.add(parent_id)

    # Match table references like "Table R301.2(1)" or "Table 403.1"
    for match in re.finditer(r'^Table\s+([GREMPT]?\d+(?:\.\d+)*(?:\([^)]+\))?)', content, re.MULTILINE | re.IGNORECASE):
        table_id = f"table-{match.group(1).lower()}"
        section_ids.add(table_id)

    # Match figure references like "Figure R301.2(4)A"
    for match in re.finditer(r'^Figure\s+([GREMPT]?\d+(?:\.\d+)*(?:\([^)]+\))?[A-Z]?)', content, re.MULTILINE | re.IGNORECASE):
        fig_id = f"figure-{match.group(1).lower()}"
        section_ids.add(fig_id)

    return section_ids


def add_anchor_ids(content: str) -> tuple[str, int]:
    """Add HTML anchor IDs to section definitions.

    Converts:
    - "SECTION R311" -> '<a id="r311"></a>**SECTION R311**'
    - "R311.1 Title" -> '<a id="r311.1"></a>**R311.1** Title'
    - "[A]101.2 Scope." -> '<a id="a101.2"></a>**[A]101.2** Scope.'

    Returns:
        Tuple of (modified_content, count_added)
    """
    count = 0

    # Add anchors to "SECTION RXXX" headers
    def add_section_anchor(match):
        nonlocal count
        section_num = match.group(1)
        anchor_id = section_num.lower()
        count += 1
        return f'<a id="{anchor_id}"></a>**SECTION {section_num}**'

    content = re.sub(
        r'^SECTION\s+([GREMPT]?\d+)',
        add_section_anchor,
        content,
        flags=re.MULTILINE
    )

    # Also bold SECTION headers that already have anchors
    def bold_existing_section(match):
        nonlocal count
        anchor_tag = match.group(1)
        section_num = match.group(2)
        count += 1
        return f'{anchor_tag}**SECTION {section_num}**'

    content = re.sub(
        r'^(<a id="[^"]+"></a>)SECTION\s+([GREMPT]?\d+)',
        bold_existing_section,
        content,
        flags=re.MULTILINE
    )

    # Add anchors to IRC subsection definitions like "R311.1 Title"
    def add_subsection_anchor(match):
        nonlocal count
        section_id = match.group(1)
        anchor_id = section_id.lower()
        rest = match.group(2)
        count += 1
        return f'<a id="{anchor_id}"></a>**{section_id}**{rest}'

    content = re.sub(
        r'^([GREMPT]\d+(?:\.\d+)+)(\s+\S)',
        add_subsection_anchor,
        content,
        flags=re.MULTILINE
    )

    # Also bold section numbers that already have anchors (from previous runs)
    # Pattern: <a id="..."></a>R311.1 Title -> <a id="..."></a>**R311.1** Title
    def bold_existing_anchor(match):
        nonlocal count
        anchor_tag = match.group(1)
        section_id = match.group(2)
        rest = match.group(3)
        count += 1
        return f'{anchor_tag}**{section_id}**{rest}'

    content = re.sub(
        r'^(<a id="[^"]+"></a>)([GREMPT]\d+(?:\.\d+)+)(\s+\S)',
        bold_existing_anchor,
        content,
        flags=re.MULTILINE
    )

    # Add anchors to IBC format with brackets like "[A]101.2 Scope."
    def add_ibc_anchor(match):
        nonlocal count
        chapter_prefix = match.group(1)
        section_num = match.group(2)
        rest = match.group(3)
        anchor_id = f"{chapter_prefix.lower()}{section_num.lower()}"
        count += 1
        return f'<a id="{anchor_id}"></a>**[{chapter_prefix}]{section_num}**{rest}'

    content = re.sub(
        r'^\[([A-Z])\](\d+(?:\.\d+)+)(\s+\S)',
        add_ibc_anchor,
        content,
        flags=re.MULTILINE
    )

    # Add anchors to plain IBC numeric sections like "101.2 Scope."
    def add_numeric_anchor(match):
        nonlocal count
        section_id = match.group(1)
        rest = match.group(2)
        anchor_id = section_id.lower()
        count += 1
        return f'<a id="{anchor_id}"></a>**{section_id}**{rest}'

    content = re.sub(
        r'^(\d+(?:\.\d+)+)(\s+\w)',
        add_numeric_anchor,
        content,
        flags=re.MULTILINE
    )

    # Add anchors to table headers
    def add_table_anchor(match):
        nonlocal count
        table_id = match.group(1)
        anchor_id = f"table-{table_id.lower()}"
        count += 1
        return f'<a id="{anchor_id}"></a>**Table {table_id}**'

    content = re.sub(
        r'^Table\s+([GREMPT]?\d+(?:\.\d+)*(?:\([^)]+\))?)',
        add_table_anchor,
        content,
        flags=re.MULTILINE | re.IGNORECASE
    )

    # Add anchors to figure headers
    def add_figure_anchor(match):
        nonlocal count
        fig_id = match.group(1)
        anchor_id = f"figure-{fig_id.lower()}"
        count += 1
        return f'<a id="{anchor_id}"></a>**Figure {fig_id}**'

    content = re.sub(
        r'^Figure\s+([GREMPT]?\d+(?:\.\d+)*(?:\([^)]+\))?[A-Z]?)',
        add_figure_anchor,
        content,
        flags=re.MULTILINE | re.IGNORECASE
    )

    return content, count


def add_section_links(content: str, valid_ids: set[str]) -> tuple[str, int]:
    """Convert section references to clickable links.

    Converts:
    - "Section R311" -> "[Section R311](#r311)"
    - "Section R311.7" -> "[Section R311.7](#r311.7)"
    - "Sections R311 and R312" -> "[Sections R311](#r311) and [R312](#r312)"
    - "Table R301.2(1)" -> "[Table R301.2(1)](#table-r301.2(1))"

    Only creates links if the target section exists in the document.

    Returns:
        Tuple of (modified_content, count_linked)
    """
    count = 0

    # Pattern for "Section RXXX" or "Section RXXX.X.X"
    def link_section_ref(match):
        nonlocal count
        prefix = match.group(1)  # "Section" or "Sections"
        section_id = match.group(2)
        anchor_id = section_id.lower()

        # Check if this section exists in the document
        if anchor_id in valid_ids or any(vid.startswith(anchor_id) for vid in valid_ids):
            count += 1
            return f'[{prefix} {section_id}](#{anchor_id})'
        else:
            # Section not found, leave as-is
            return match.group(0)

    # Match "Section R311" or "Section R311.7.10"
    # Use negative lookbehind to avoid matching already-linked text (inside [])
    content = re.sub(
        r'(?<!\[)\b(Sections?)\s+([GREMPT]\d+(?:\.\d+)*)',
        link_section_ref,
        content
    )

    # Pattern for table references like "Table R301.2(1)"
    def link_table_ref(match):
        nonlocal count
        table_id = match.group(1)
        anchor_id = f"table-{table_id.lower()}"

        if anchor_id in valid_ids:
            count += 1
            return f'[Table {table_id}](#{anchor_id})'
        else:
            return match.group(0)

    content = re.sub(
        r'\bTable\s+([GREMPT]\d+(?:\.\d+)*(?:\([^)]+\))?)',
        link_table_ref,
        content
    )

    # Pattern for figure references like "Figure R301.2(4)A"
    def link_figure_ref(match):
        nonlocal count
        fig_id = match.group(1)
        anchor_id = f"figure-{fig_id.lower()}"

        if anchor_id in valid_ids:
            count += 1
            return f'[Figure {fig_id}](#{anchor_id})'
        else:
            return match.group(0)

    content = re.sub(
        r'\bFigure\s+([GREMPT]\d+(?:\.\d+)*(?:\([^)]+\))?[A-Z]?)',
        link_figure_ref,
        content
    )

    return content, count


def process_file(filepath: Path) -> tuple[int, int]:
    """Process a single markdown file to add section links.

    Returns:
        Tuple of (anchors_added, links_created)
    """
    content = filepath.read_text(encoding='utf-8')

    # First, extract all section IDs that exist in the document
    valid_ids = extract_section_ids(content)
    print(f"  Found {len(valid_ids)} section definitions")

    # Add anchor IDs to section definitions
    content, anchors_added = add_anchor_ids(content)
    print(f"  Added {anchors_added} anchor IDs")

    # Convert references to links
    content, links_created = add_section_links(content, valid_ids)
    print(f"  Created {links_created} cross-reference links")

    # Write back to file
    filepath.write_text(content, encoding='utf-8')

    return anchors_added, links_created


def main():
    if len(sys.argv) < 2:
        # Default to IRC and IBC files
        base_dir = Path(__file__).parent.parent / 'output'
        files = [
            base_dir / 'Cochise_County_IRC_2015.md',
            base_dir / 'Cochise_County_IBC_2015.md',
        ]
    else:
        files = [Path(arg) for arg in sys.argv[1:]]

    total_anchors = 0
    total_links = 0

    for filepath in files:
        if filepath.exists():
            print(f"Processing {filepath.name}...")
            anchors, links = process_file(filepath)
            total_anchors += anchors
            total_links += links
        else:
            print(f"File not found: {filepath}")

    print(f"\nTotal: {total_anchors} anchors added, {total_links} cross-reference links created")


if __name__ == '__main__':
    main()
