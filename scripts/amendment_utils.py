#!/usr/bin/env python3
"""
Shared utilities for applying building code amendments.

This module provides common functions for applying Cochise County local amendments
to ICC base codes (IBC, IRC, IPC, etc.) with consistent strikethrough/insertion formatting.
"""

import json
import re
from pathlib import Path
from typing import Tuple, List, Dict, Any, Optional


# Common amendment operation types
OPERATION_REPLACE = 'replace'
OPERATION_DELETE = 'delete'
OPERATION_INSERT = 'insert'
OPERATION_MODIFY = 'modify'
OPERATION_APPEND = 'append'


def load_document(filepath: Path) -> str:
    """Load a document from file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()


def save_document(filepath: Path, content: str) -> None:
    """Save a document to file."""
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)


def load_amendments(filepath: Path) -> Dict[str, Any]:
    """Load structured amendments from JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def create_amendment_marker(number: int, description: str = '', deleted: bool = False,
                            inserted: bool = False, replaced: bool = False) -> str:
    """Create a standardized amendment marker.

    Args:
        number: Amendment number
        description: Optional description text
        deleted: If True, marks section as deleted
        inserted: If True, marks as new section inserted
        replaced: If True, marks section as replaced

    Returns:
        Formatted amendment marker string
    """
    if deleted:
        return f'**[COCHISE COUNTY AMENDMENT #{number}: SECTION DELETED]**'
    elif inserted:
        return f'**[COCHISE COUNTY AMENDMENT #{number} - NEW SUBSECTION]**'
    elif replaced:
        return f'**[COCHISE COUNTY AMENDMENT #{number}: SECTION DELETED AND REPLACED]**'
    elif description:
        return f'**[COCHISE COUNTY AMENDMENT #{number}]** {description}'
    else:
        return f'**[COCHISE COUNTY AMENDMENT #{number}]**'


def wrap_deleted_text(text: str) -> str:
    """Wrap text in strikethrough (deleted) HTML tags."""
    return f'<del>{text}</del>'


def wrap_inserted_text(text: str) -> str:
    """Wrap text in insertion HTML tags."""
    return f'<ins>{text}</ins>'


def clean_nested_tags(text: str) -> str:
    """Remove any existing del/ins tags and amendment markers to prevent nesting.

    Args:
        text: Text that may contain existing tags

    Returns:
        Cleaned text without nested tags
    """
    # Remove existing HTML tags
    text = re.sub(r'<del>|</del>|<ins>|</ins>', '', text)
    # Remove existing amendment markers
    text = re.sub(r'\*\*\[COCHISE COUNTY AMENDMENT #\d+[^\]]*\]\*\*\s*', '', text)
    return text


def apply_section_replacement(
    doc: str,
    section_pattern: str,
    next_section_pattern: str,
    amendment_number: int,
    new_text: str,
    truncate_old: int = 0
) -> Tuple[str, bool, str]:
    """Replace an entire section with new text.

    Args:
        doc: Document text
        section_pattern: Regex pattern for section header
        next_section_pattern: Regex pattern for the following section
        amendment_number: Amendment number for marker
        new_text: New text to insert
        truncate_old: If > 0, only show first N characters of old text

    Returns:
        Tuple of (modified_doc, success, error_message)
    """
    pattern = rf'({section_pattern}\n\n)(.+?)({next_section_pattern})'
    match = re.search(pattern, doc, re.DOTALL)

    if not match:
        return doc, False, 'Section boundary not found'

    old_content = match.group(2).strip()
    clean_old = clean_nested_tags(old_content)

    if truncate_old > 0 and len(clean_old) > truncate_old:
        old_display = clean_old[:truncate_old] + '...'
    else:
        old_display = clean_old

    replacement = (
        f'{match.group(1)}{create_amendment_marker(amendment_number)}\n\n'
        f'{wrap_deleted_text(old_display)}\n\n'
        f'{wrap_inserted_text(new_text)}{match.group(3)}'
    )

    modified = doc[:match.start()] + replacement + doc[match.end():]
    return modified, True, ''


def apply_section_deletion(
    doc: str,
    section_pattern: str,
    next_section_pattern: str,
    amendment_number: int,
    truncate_old: int = 0
) -> Tuple[str, bool, str]:
    """Mark an entire section as deleted.

    Args:
        doc: Document text
        section_pattern: Regex pattern for section header
        next_section_pattern: Regex pattern for the following section
        amendment_number: Amendment number for marker
        truncate_old: If > 0, only show first N characters of old text

    Returns:
        Tuple of (modified_doc, success, error_message)
    """
    pattern = rf'({section_pattern}\n\n)(.+?)({next_section_pattern})'
    match = re.search(pattern, doc, re.DOTALL)

    if not match:
        return doc, False, 'Section boundary not found'

    old_content = match.group(2).strip()
    clean_old = clean_nested_tags(old_content)

    if truncate_old > 0 and len(clean_old) > truncate_old:
        old_display = clean_old[:truncate_old] + '...'
    else:
        old_display = clean_old

    replacement = (
        f'{match.group(1)}{create_amendment_marker(amendment_number, deleted=True)}\n\n'
        f'{wrap_deleted_text(old_display)}{match.group(3)}'
    )

    modified = doc[:match.start()] + replacement + doc[match.end():]
    return modified, True, ''


def apply_text_insertion(
    doc: str,
    section_pattern: str,
    next_section_pattern: str,
    amendment_number: int,
    insertion_text: str
) -> Tuple[str, bool, str]:
    """Insert text at the end of a section.

    Args:
        doc: Document text
        section_pattern: Regex pattern for section header
        next_section_pattern: Regex pattern for the following section
        amendment_number: Amendment number for marker
        insertion_text: Text to insert

    Returns:
        Tuple of (modified_doc, success, error_message)
    """
    pattern = rf'({section_pattern}\n\n)(.+?)({next_section_pattern})'
    match = re.search(pattern, doc, re.DOTALL)

    if not match:
        return doc, False, 'Section boundary not found'

    old_content = match.group(2).strip()
    new_content = (
        f'{old_content}\n\n'
        f'{wrap_inserted_text(insertion_text)} {create_amendment_marker(amendment_number)}'
    )

    replacement = f'{match.group(1)}{new_content}{match.group(3)}'
    modified = doc[:match.start()] + replacement + doc[match.end():]
    return modified, True, ''


def apply_new_subsection(
    doc: str,
    parent_section_pattern: str,
    next_section_pattern: str,
    amendment_number: int,
    subsection_text: str
) -> Tuple[str, bool, str]:
    """Insert a new subsection after a parent section.

    Args:
        doc: Document text
        parent_section_pattern: Regex pattern for parent section
        next_section_pattern: Regex pattern for the following section
        amendment_number: Amendment number for marker
        subsection_text: Full text of new subsection including header

    Returns:
        Tuple of (modified_doc, success, error_message)
    """
    pattern = rf'({parent_section_pattern}\n\n.+?)({next_section_pattern})'
    match = re.search(pattern, doc, re.DOTALL)

    if not match:
        return doc, False, 'Parent section not found'

    insertion = (
        f'\n\n{create_amendment_marker(amendment_number, inserted=True)}\n\n'
        f'{wrap_inserted_text(subsection_text)}'
    )

    modified = doc[:match.end(1)] + insertion + doc[match.start(2):]
    return modified, True, ''


def apply_text_replacement(
    doc: str,
    old_text: str,
    new_text: str,
    amendment_number: int,
    occurrence: int = 1
) -> Tuple[str, bool, str]:
    """Replace specific text with new text.

    Args:
        doc: Document text
        old_text: Text to find and replace
        new_text: Replacement text
        amendment_number: Amendment number for marker
        occurrence: Which occurrence to replace (1-based), 0 for all

    Returns:
        Tuple of (modified_doc, success, error_message)
    """
    if old_text not in doc:
        return doc, False, f'Text not found: {old_text[:50]}...'

    if occurrence == 0:
        # Replace all occurrences
        replacement = f'{wrap_deleted_text(old_text)} {wrap_inserted_text(new_text)} {create_amendment_marker(amendment_number)}'
        modified = doc.replace(old_text, replacement)
        return modified, True, ''
    else:
        # Replace specific occurrence
        count = doc.count(old_text)
        if count < occurrence:
            return doc, False, f'Only {count} occurrences found, wanted #{occurrence}'

        # Find the nth occurrence
        pos = 0
        for _ in range(occurrence):
            pos = doc.find(old_text, pos)
            if _ < occurrence - 1:
                pos += len(old_text)

        replacement = f'{wrap_deleted_text(old_text)} {wrap_inserted_text(new_text)} {create_amendment_marker(amendment_number)}'
        modified = doc[:pos] + replacement + doc[pos + len(old_text):]
        return modified, True, ''


def apply_word_deletion(
    doc: str,
    word: str,
    amendment_number: int,
    section_pattern: Optional[str] = None
) -> Tuple[str, bool, str]:
    """Delete a specific word from the document.

    Args:
        doc: Document text
        word: Word to delete
        amendment_number: Amendment number for marker
        section_pattern: Optional pattern to limit search scope

    Returns:
        Tuple of (modified_doc, success, error_message)
    """
    if word not in doc:
        return doc, False, f'Word not found: {word}'

    replacement = f'{wrap_deleted_text(word)} {create_amendment_marker(amendment_number)}'
    modified = doc.replace(word, replacement, 1)
    return modified, True, ''


def generate_report(
    applied: List[str],
    errors: List[str],
    total_amendments: int,
    code_name: str = 'Code'
) -> str:
    """Generate a formatted report of amendment application results.

    Args:
        applied: List of successfully applied amendments
        errors: List of errors encountered
        total_amendments: Total number of amendments expected
        code_name: Name of the code (IBC, IRC, etc.)

    Returns:
        Formatted report string
    """
    lines = [
        '=' * 70,
        f'RESULTS: {len(applied)}/{total_amendments} {code_name} amendments successfully applied',
        '=' * 70,
        '',
        'Successfully Applied:'
    ]

    for item in applied:
        lines.append(f'  [OK] {item}')

    if errors:
        lines.append(f'\nErrors ({len(errors)}):')
        for item in errors:
            lines.append(f'  [!] {item}')

    success_rate = len(applied) / total_amendments * 100 if total_amendments > 0 else 0
    lines.append(f'\nSuccess rate: {success_rate:.1f}%')

    return '\n'.join(lines)


def convert_markdown_to_html(markdown_content: str, title: str) -> str:
    """Convert markdown content to HTML with amendment styling.

    Args:
        markdown_content: Markdown text with del/ins tags
        title: Document title

    Returns:
        Complete HTML document
    """
    import markdown as md

    # Convert markdown to HTML, preserving raw HTML tags like <del> and <ins>
    html_body = md.markdown(markdown_content, extensions=['extra', 'sane_lists', 'nl2br'])

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen-Sans, Ubuntu, Cantarell, "Helvetica Neue", sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            line-height: 1.6;
        }}
        del {{
            background-color: #ffcccc;
            text-decoration: line-through;
            color: #990000;
        }}
        ins {{
            background-color: #ccffcc;
            text-decoration: none;
            color: #006600;
            font-weight: bold;
        }}
        h1, h2, h3, h4 {{
            color: #333;
        }}
        code {{
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
        }}
        pre {{
            background-color: #f4f4f4;
            padding: 10px;
            border-radius: 5px;
            overflow-x: auto;
        }}
    </style>
</head>
<body>
{html_body}
</body>
</html>'''
