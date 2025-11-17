#!/usr/bin/env python3
"""
Clean historical version prompts from extracted ICC code documents.

Removes the web UI artifacts like:
"You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss"

Also removes ICC Digital Codes breadcrumb navigation like:
"Codes / I-Codes / 2015 International Residential Code (IRC)"
"""

import re
import sys
from pathlib import Path


def clean_icc_breadcrumbs(content: str) -> tuple[str, int]:
    """Remove ICC Digital Codes breadcrumb navigation from content.

    Removes patterns like:
    - "Codes / I-Codes / 2015 International Residential Code (IRC)"
    - "Codes / I-Codes / 2015 International Building Code (IBC)"
    - "Codes / I-Codes / 2015 International Fuel Gas Code (IFGC)"

    Returns:
        Tuple of (cleaned_content, count_removed)
    """
    # Pattern matches ICC breadcrumb navigation
    # Format: "Codes / I-Codes / 2015 International [Type] Code ([ABBR])"
    # [Type] can be one or more words (e.g., "Fuel Gas", "Residential")
    pattern = r'Codes\s*/\s*I-Codes\s*/\s*\d{4}\s+International\s+[A-Za-z\s]+Code\s*\([A-Z]+\)\s*\n?'

    # Count occurrences before removal
    count = len(re.findall(pattern, content))

    # Remove all occurrences
    cleaned = re.sub(pattern, '', content)

    return cleaned, count


def clean_chapter_headers(content: str) -> tuple[str, int]:
    """Remove redundant chapter header blocks that appear after separator lines.

    After extracting from ICC, we get duplicate info like:
    ## CHAPTER 1
    ### SCOPE AND ADMINISTRATION
    ================================================================================
    Chapter 2 DefinitionsSECTION R201    <-- REMOVE THIS LINE (concatenated)
    GENERAL                               <-- REMOVE
    R201.1 Scope.                         <-- KEEP (actual content starts here)

    This function removes the concatenated chapter header lines.

    Returns:
        Tuple of (cleaned_content, count_fixed)
    """
    count = 0

    # Remove concatenated chapter header lines
    # Pattern: "Chapter X TitleSECTION XXX\nGENERAL/CRITERIA/etc\n"
    # Examples:
    #   "Chapter 2 DefinitionsSECTION R201\nGENERAL\n\n"
    #   "Chapter 24 Fuel GasSECTION G2401 (101)\n"
    #   "Chapter 25 Plumbing AdministrationSECTION P2501\n"
    pattern = (
        r'^Chapter\s+\d+\s+.+?SECTION\s+[GREMPT]?\d+(?:\s*\(\d+\))?\s*\n'  # Concatenated line (non-greedy to stop at SECTION)
        r'(?:[A-Z][A-Z\s\-]+\n)?'  # Optional category line (GENERAL, DESIGN CRITERIA, etc.)
        r'(?:ES\s*\n)?'  # Optional "ES" line (appears in some chapters)
        r'\n?'  # Optional blank line
    )

    matches = re.findall(pattern, content, re.MULTILINE)
    count += len(matches)

    # Remove the redundant lines entirely
    content = re.sub(pattern, '', content, flags=re.MULTILINE)

    return content, count


def clean_insights_blocks(content: str) -> tuple[str, int]:
    """Remove ICC Digital Codes 'INSIGHTS' advertisement lines.

    These are promotional links to paid features like 'Code Change Details'.
    Examples: "INSIGHTS" or "INSIGHTS (1)" appearing on their own lines.
    Note: Lines may have leading whitespace like " INSIGHTS (1)".

    Returns:
        Tuple of (cleaned_content, count_removed)
    """
    # Pattern matches "INSIGHTS" with optional space and "(N)" on its own line
    # The actual format is " INSIGHTS (1)" with leading space and space before parenthesis
    # Also removes surrounding blank lines to avoid double spacing
    pattern = r'\n+^\s*INSIGHTS\s*(?:\(\d+\))?\s*$\n+'

    count = len(re.findall(pattern, content, re.MULTILINE))
    cleaned = re.sub(pattern, '\n\n', content, flags=re.MULTILINE)

    return cleaned, count


def clean_concatenated_section_headers(content: str) -> tuple[str, int]:
    """Remove concatenated section headers like 'SECTIONR102 APPLICABILITY R102.1 General.'

    These appear when section labels are merged with subsection content.
    We want to keep only the subsection part (e.g., 'R102.1 General.').

    Returns:
        Tuple of (cleaned_content, count_removed)
    """
    # Pattern: SECTIONRXXX TITLE RXXX.X Content
    # This matches lines like "SECTIONR102 APPLICABILITY R102.1 General."
    # and extracts just "R102.1 General."
    pattern = r'^SECTION[REM]?\d+\s+[A-Z][A-Z\s]+\s+([REM]\d+\.\d+)'

    count = len(re.findall(pattern, content, re.MULTILINE))

    # Replace with just the section number part
    cleaned = re.sub(pattern, r'\1', content, flags=re.MULTILINE)

    return cleaned, count


def clean_es_markers(content: str) -> tuple[str, int]:
    """Remove 'ES' markers from ICC Digital Codes interface.

    These appear to be navigation/edit markers from the web interface.
    They appear as standalone "ES" on their own line.

    Returns:
        Tuple of (cleaned_content, count_removed)
    """
    # Pattern matches "ES" on its own line, with surrounding blank lines
    pattern = r'\n^ES\s*$\n'

    count = len(re.findall(pattern, content, re.MULTILINE))
    cleaned = re.sub(pattern, '\n', content, flags=re.MULTILINE)

    return cleaned, count


def clean_historical_prompts(content: str) -> tuple[str, int]:
    """Remove historical version prompts, ICC breadcrumbs, and other artifacts from content.

    Returns:
        Tuple of (cleaned_content, total_count_removed)
    """
    total_count = 0

    # Pattern matches the three-line prompt block
    # Handles optional leading whitespace
    pattern = r'\s*You are viewing a Historical version of this title\. Do you want to view the most recent version\?\s*\nYes\s*\nNo, Dismiss\s*\n?'

    # Count occurrences before removal
    count = len(re.findall(pattern, content))
    total_count += count

    # Remove all occurrences
    cleaned = re.sub(pattern, '', content)

    # Also clean ICC breadcrumbs
    cleaned, breadcrumb_count = clean_icc_breadcrumbs(cleaned)
    total_count += breadcrumb_count

    # Clean redundant chapter headers (concatenated lines)
    cleaned, chapter_count = clean_chapter_headers(cleaned)
    total_count += chapter_count

    # Clean INSIGHTS advertisement blocks
    cleaned, insights_count = clean_insights_blocks(cleaned)
    total_count += insights_count

    # Clean concatenated section headers
    cleaned, section_count = clean_concatenated_section_headers(cleaned)
    total_count += section_count

    # Clean ES markers (navigation artifacts)
    cleaned, es_count = clean_es_markers(cleaned)
    total_count += es_count

    return cleaned, total_count


def clean_file(filepath: Path) -> int:
    """Clean historical prompts from a file.

    Returns:
        Number of prompts removed
    """
    content = filepath.read_text(encoding='utf-8')
    cleaned, count = clean_historical_prompts(content)

    if count > 0:
        filepath.write_text(cleaned, encoding='utf-8')
        print(f"Removed {count} historical version prompts from {filepath.name}")
    else:
        print(f"No historical version prompts found in {filepath.name}")

    return count


def main():
    if len(sys.argv) < 2:
        # Default to cleaning IRC and IBC files
        base_dir = Path(__file__).parent.parent / 'output'
        files = [
            base_dir / 'Cochise_County_IRC_2015.md',
            base_dir / 'Cochise_County_IBC_2015.md',
        ]
    else:
        files = [Path(arg) for arg in sys.argv[1:]]

    total_removed = 0
    for filepath in files:
        if filepath.exists():
            total_removed += clean_file(filepath)
        else:
            print(f"File not found: {filepath}")

    print(f"\nTotal: {total_removed} historical version prompts removed")


if __name__ == '__main__':
    main()
