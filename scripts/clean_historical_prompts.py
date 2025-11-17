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


def clean_historical_prompts(content: str) -> tuple[str, int]:
    """Remove historical version prompts and ICC breadcrumbs from content.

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
