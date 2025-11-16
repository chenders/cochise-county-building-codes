#!/usr/bin/env python3
"""
Parse Cochise County amendment instructions into structured operations.

This script converts natural language amendment instructions like:
  "At Section R101.1 Title, change to read: '...'"
into structured operations that can be applied programmatically.
"""

import json
import re
from pathlib import Path
from dataclasses import dataclass
from typing import List, Optional
from enum import Enum


class OperationType(Enum):
    REPLACE = "replace"           # Replace entire section content
    INSERT_AFTER = "insert_after" # Insert new content after section
    INSERT_SUBSECTION = "insert_subsection"  # Insert new numbered subsection
    DELETE = "delete"             # Delete entire section
    MODIFY_TEXT = "modify_text"   # Change specific text within section
    DELETE_WORD = "delete_word"   # Delete specific word/phrase
    RETITLE = "retitle"           # Change section title only
    APPEND = "append"             # Add to end of section
    ADOPT = "adopt"               # Adopt appendices or provisions
    MANUAL_REVIEW = "manual_review"  # Too complex for automatic parsing


@dataclass
class ParsedAmendment:
    """Structured representation of an amendment operation."""
    code: str                     # IRC, IPC, IMC, etc.
    amendment_number: str         # "1", "2", etc.
    operation: OperationType      # Type of modification
    target_section: str           # Section number (e.g., "R101.1", "E3601.6")
    target_title: Optional[str]   # If retitling
    new_text: Optional[str]       # Replacement/addition text
    old_text: Optional[str]       # Text to find/replace (for MODIFY_TEXT)
    page: int                     # Source page number
    original_instruction: str     # Original text for reference
    confidence: float             # Parsing confidence (0.0-1.0)
    notes: List[str]              # Any parsing notes or warnings


def normalize_section_number(section: str, code: str) -> str:
    """Normalize section numbers to consistent format."""
    # Strip whitespace
    section = section.strip()

    # Add code prefix if missing (e.g., "105.2" -> "R105.2" for IRC)
    if code == "IRC" and not section.startswith("R") and not section.startswith("E"):
        if section[0].isdigit():
            section = "R" + section

    return section


def parse_replace_instruction(text: str) -> tuple[str, str]:
    """Extract section number and replacement text from REPLACE instruction."""
    # Patterns for different replace instructions
    # Note: (?:Section|Article) handles both IBC/IRC (Section) and NEC (Article) terminology
    patterns = [
        # "At Section R101.1 Title, change to read: "..." or "At Article 210.8 (A)(5) – Amend to read:"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*)\s+[–\-\s]*(?:change|Change|amend|Amend)\s+to\s+read:\s*["\']?(.+)',
        # "At Section 305.5 (1), Change to read, "..." (with comma instead of colon)
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*),?\s+(?:change|Change)\s+to\s+read,\s*["\']?(.+)',
        # "At Section R101.1 Title, change to read: "..."
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\([^\)]+\))?)\s+([^,]+),\s+(?:change|Change|amend|Amend)\s+to\s+read:\s*["\'](.+)["\']?',
        # "At Section R101.1, change to read: "..." or "shall be amended to read:" or "Change it to read:"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\([^\)]+\))?)[^,]*,\s+(?:change|Change|amend|Amend|shall\s+be\s+amended)\s+(?:it\s+)?to\s+read:\s*["\']?(.+)',
        # "At Section R101.1 change to read: "..."
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\([^\)]+\))?)\s+(?:change|Change|amend|Amend)\s+to\s+read:\s*["\'](.+)["\']?',
        # "At Section R606.12.2.3.3, end of first paragraph, change to read:"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\([^\)]+\))?),\s+[^:]+,\s+(?:change|Change)\s+to\s+read:\s*["\']?(.+)',
        # "At Article 410.30 (B)(3) – Amend the first sentence:" - partial sentence replacement
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*)\s+[–\-\s]+(?:amend|Amend)\s+the\s+(?:first|second|third)\s+sentence:\s*(.+)',
        # "At Section 101.1, replace second sentence with:" or "replace first sentence to read:"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*),?\s+replace\s+(?:first|second|third)\s+sentence\s+(?:with|to\s+read)[:\s,]+["\']?(.+)',
        # "At Section 105.4.1, change the second sentence to read:" or "change last paragraph to read:"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*),?\s+change\s+(?:the\s+)?(?:first|second|third|last)\s+(?:sentence|paragraph)\s+to\s+read[:\s,]+["\']?(.+)',
        # "At Section 105.2 Work Exempt from permit, shall be amended to read:"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*)\s+[^,]+,\s+shall\s+be\s+amended\s+to\s+read:\s*(.+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match:
            groups = match.groups()
            section = groups[0]
            new_text = groups[-1].strip().rstrip('"\'')
            return section, new_text

    return None, None


def parse_insert_subsection(text: str) -> tuple[str, str]:
    """Parse instructions to insert new subsection."""
    # "At Section R302.6, insert new subsection R302.6.1 Attic..." or with space before comma
    pattern = r'At\s+Section\s+([A-Z]?\d+[\.\d]*)\s*,\s+insert\s+new\s+subsection\s+([A-Z]?\d+[\.\d]+)\s+(.+)'
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match:
        parent_section = match.group(1)
        new_subsection = match.group(2)
        content = match.group(3)
        return new_subsection, content
    return None, None


def parse_insert_after(text: str) -> tuple[str, str]:
    """Parse instructions to insert text after existing content."""
    patterns = [
        # "insert the following after the second sentence:"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*),\s+insert\s+the\s+following\s+after[^:]+:\s*["\']?(.+)',
        # "add the following after..."
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*),\s+add\s+the\s+following\s+after[^:]+:\s*["\']?(.+)',
        # "insert after the first sentence:" (direct insert, no "the following")
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*),?\s+insert\s+after\s+the\s+(?:first|second|third)?\s*(?:sentence|paragraph)[,:\s]+["\']?(.+)',
        # "add to the end of the first sentence,"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*),?\s+add\s+to\s+the\s+end\s+of\s+the\s+(?:first|second|third)?\s*(?:sentence|paragraph|section)[,:\s]+["\']?(.+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1), match.group(2).strip().rstrip('"\'')

    return None, None


def parse_modify_text(text: str) -> tuple[str, str, str]:
    """Parse instructions to change specific text within section."""
    patterns = [
        # "At Section R302.6, change the references of '1/2-inch gypsum board' to '5/8-inch Type X gypsum board'"
        r'At\s+(?:Section|Table)\s+([A-Z]?\d+[\.\d]*(?:\([^\)]+\))?),\s+change\s+the\s+(?:references?|text)\s+of\s+["\']([^"\']+)["\']\s+to\s+["\']([^"\']+)["\']',
        # Handle spaces in fractions: "1 / 2-inch"
        r'At\s+(?:Section|Table)\s+([A-Z]?\d+[\.\d]*(?:\([^\)]+\))?),\s+change\s+the\s+(?:references?|text)\s+of\s+"([^"]+)"\s+to\s+"([^"]+)"',
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1), match.group(2), match.group(3)
    return None, None, None


def parse_delete_instruction(text: str) -> tuple[str, str]:
    """Parse delete instructions."""
    # "At Section 103.2, Delete the entire section"
    pattern = r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*),?\s+[Dd]elete\s+(?:the\s+)?entire\s+section'
    match = re.search(pattern, text)
    if match:
        return match.group(1), "entire"

    # "At Chapter 11- Delete this chapter"
    pattern = r'At\s+Chapter\s+(\d+)\s*-?\s*[Dd]elete\s+this\s+chapter'
    match = re.search(pattern, text)
    if match:
        return f"Chapter {match.group(1)}", "chapter"

    # "delete the word 'X'"
    pattern = r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*[^,]*),?\s+delete\s+the\s+word\s+["\']([^"\']+)["\']'
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return match.group(1), f"word:{match.group(2)}"

    # "delete reference to X" or "delete the reference to X"
    pattern = r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*),?\s+delete\s+(?:the\s+)?reference\s+to\s+(.+?)(?:\s+and\s+|\s*\.)'
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return match.group(1), f"reference:{match.group(2).strip()}"

    # "delete the exception" or "delete the second sentence"
    pattern = r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*),?\s+delete\s+the\s+(exception|first\s+sentence|second\s+sentence|third\s+sentence)'
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return match.group(1), match.group(2).strip()

    return None, None


def parse_append_instruction(text: str) -> tuple[str, str]:
    """Parse instructions to add text at end of section."""
    patterns = [
        # "amend by adding the following at the end"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*),?\s+(?:amend|Amend)\s+by\s+adding\s+(?:the\s+following\s+)?(?:at\s+the\s+end|to\s+the\s+end)[^:]*:\s*["\']?(.+)',
        # "amend by adding a second paragraph:" or "amend by adding Article X.X"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*)\s+[–\-\s]*(?:amend|Amend)\s+by\s+adding\s+(?:a\s+)?(?:second\s+)?(?:paragraph|Article\s+[\d\.]+)[:\s]*(.+)',
        # "amend by adding the following after" or "amend by adding the following before"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*)\s+[–\-\s,]*(?:amend|Amend)\s+by\s+adding\s+(?:the\s+following\s+)?(?:after|before)[^:]*:\s*["\']?(.+)',
        # "amend by adding –" (just adding content, NEC style with em dash)
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*(?:\s*\([^\)]+\))*)\s+[–\-\s]*(?:amend|Amend)\s+by\s+adding\s+[–\-]\s*(.+)',
        # "add to the end of the section"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*),?\s+add\s+(?:to\s+)?(?:the\s+)?end[^:]*:\s*["\']?(.+)',
        # "insert at the end of this section:"
        r'At\s+(?:Section|Article)\s+([A-Z]?\d+[\.\d]*),?\s+insert\s+at\s+the\s+end\s+of\s+this\s+section:\s*(.+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1), match.group(2).strip().rstrip('"\'')

    return None, None


def parse_simple_insert(text: str) -> tuple[str, str]:
    """Parse simple insert instructions."""
    patterns = [
        # "At Section 101.1, insert 'text'" or "insert "Cochise County""
        r'At\s+Section\s+([A-Z]?\d+[\.\d]*),\s+insert\s+"([^"]+)"\s*\.',
        r'At\s+Section\s+([A-Z]?\d+[\.\d]*),\s+insert\s+\'([^\']+)\'\s*\.',
        # Curly quotes version: insert "text"
        r'At\s+Section\s+([A-Z]?\d+[\.\d]*),\s+insert\s+"([^"]+)"\s*\.',
        # "At Section 903.1, insert in the [number], '6'"
        r'At\s+Section\s+([A-Z]?\d+[\.\d]*),\s+insert\s+in\s+the\s+\[[^\]]+\],?\s*["\']?(.+?)["\']?\s*\.',
        # "insert a second paragraph to read:"
        r'At\s+Section\s+([A-Z]?\d+[\.\d]*)\s*,?\s+insert\s+a\s+(?:second|new)\s+paragraph\s+to\s+read:\s*["\']?(.+)',
        # "insert after the first sentence:" or "insert after the paragraph,"
        r'At\s+Section\s+([A-Z]?\d+[\.\d]*)\s*,?\s+insert\s+after\s+(?:the\s+)?(?:first|second|third)?\s*(?:sentence|paragraph)[^:]*:\s*["\']?(.+)',
        # "insert a new paragraph at the end of the section to read:"
        r'At\s+Section\s+([A-Z]?\d+[\.\d]*)\s*,?\s+insert\s+a?\s*new\s+paragraph\s+at\s+the\s+end[^:]*:\s*["\']?(.+)',
        # "add the definition,"
        r'At\s+Section\s+([A-Z]?\d+[\.\d]*)\s*,?\s+add\s+the\s+definition,?\s*["\']?(.+)',
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1), match.group(2).strip().rstrip('"\'')

    return None, None


def parse_delete_and_insert(text: str) -> tuple[str, str]:
    """Parse delete and insert (replace) instructions."""
    patterns = [
        # "Delete the entire section and insert:"
        r'At\s+Section\s+([A-Z]?\d+[\.\d]*),?\s+[Dd]elete\s+the\s+entire\s+section\s+and\s+insert[^:]*:\s*(.+)',
        # "Delete the entire section and insert in lieu thereof"
        r'At\s+Section\s+([A-Z]?\d+[\.\d]*),?\s+[Dd]elete\s+the\s+entire\s+section\s+and\s+insert\s+in\s+lieu\s+thereof\s+(.+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1), match.group(2).strip()
    return None, None


def parse_amend_sentence(text: str) -> tuple[str, str]:
    """Parse instructions to amend a specific sentence."""
    # "amend the second sentence to read:"
    pattern = r'At\s+Section\s+([A-Z]?\d+[\.\d]*)\s+amend\s+(?:the\s+)?(?:second|first|third)?\s*sentence\s+to\s+read:\s*["\']?(.+)'
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1), match.group(2).strip().rstrip('"\'')
    return None, None


def normalize_quotes(text: str) -> str:
    """Normalize curly/smart quotes to straight quotes and fix PDF extraction artifacts."""
    # Left and right double curly quotes -> straight double quote
    text = text.replace('\u201c', '"').replace('\u201d', '"')
    # Left and right single curly quotes -> straight single quote
    text = text.replace('\u2018', "'").replace('\u2019', "'")
    # Fix common PDF extraction word splits (space in middle of word)
    text = re.sub(r'paragr\s+aph', 'paragraph', text)
    text = re.sub(r'sent\s+ence', 'sentence', text)
    text = re.sub(r'sec\s+tion', 'section', text)
    text = re.sub(r'excep\s+tion', 'exception', text)
    return text


def parse_single_amendment(amendment: dict, code: str) -> ParsedAmendment:
    """Parse a single amendment into structured format."""
    number = amendment['number']
    text = normalize_quotes(amendment['text'])  # Normalize curly quotes to straight
    page = amendment['page']
    section = amendment.get('section', '')

    notes = []
    operation = OperationType.MANUAL_REVIEW
    target_section = section
    new_text = None
    old_text = None
    target_title = None
    confidence = 0.0

    # Try to determine operation type from instruction text
    text_lower = text.lower()

    # DELETE AND REPLACE operations (must check before DELETE)
    if 'delete the entire section and insert' in text_lower:
        sec, new = parse_delete_and_insert(text)
        if sec and new:
            operation = OperationType.REPLACE
            target_section = normalize_section_number(sec, code)
            new_text = new
            confidence = 0.90
            notes.append("Delete and replace operation")
        else:
            notes.append("Could not parse delete-and-insert")
            confidence = 0.3

    # DELETE operations
    elif 'delete the entire section' in text_lower or 'delete this chapter' in text_lower:
        operation = OperationType.DELETE
        sec, what = parse_delete_instruction(text)
        if sec:
            target_section = normalize_section_number(sec, code)
            confidence = 0.95
            notes.append(f"Delete operation: {what}")

    # DELETE WORD operations
    elif 'delete the word' in text_lower or 'delete the reference' in text_lower or 'delete reference to' in text_lower or 'delete the exception' in text_lower or 'delete the second sentence' in text_lower or 'delete the first sentence' in text_lower:
        operation = OperationType.DELETE_WORD
        sec, what = parse_delete_instruction(text)
        if sec:
            target_section = normalize_section_number(sec, code)
            if what and what.startswith('word:'):
                old_text = what[5:]
            confidence = 0.75
            notes.append("Word deletion - may need manual verification")

    # REPLACE operations (change to read)
    elif 'change to read:' in text_lower or 'change to read,' in text_lower or 'amend to read:' in text_lower or 'change it to read:' in text_lower or 'shall be amended to read:' in text_lower or 'replace second sentence' in text_lower or 'replace first sentence' in text_lower or re.search(r'amend the (first|second|third) sentence:', text_lower) or re.search(r'change (the\s+)?(first|second|third|last)\s+(sentence|paragraph)\s+to\s+read', text_lower):
        sec, new = parse_replace_instruction(text)
        if sec and new:
            operation = OperationType.REPLACE
            target_section = normalize_section_number(sec, code)
            new_text = new
            confidence = 0.90
        else:
            notes.append("Could not extract replacement text")
            confidence = 0.3

    # INSERT SUBSECTION operations
    elif 'insert new subsection' in text_lower:
        operation = OperationType.INSERT_SUBSECTION
        new_sec, content = parse_insert_subsection(text)
        if new_sec:
            target_section = normalize_section_number(new_sec, code)
            new_text = content
            confidence = 0.85
        else:
            notes.append("Could not parse subsection insertion")
            confidence = 0.3

    # MODIFY TEXT operations (change X to Y)
    elif 'change the reference' in text_lower or 'change the text' in text_lower:
        sec, old, new = parse_modify_text(text)
        if all([sec, old, new]):
            operation = OperationType.MODIFY_TEXT
            target_section = normalize_section_number(sec, code)
            old_text = old
            new_text = new
            confidence = 0.90
        else:
            notes.append("Could not parse text modification")
            confidence = 0.3

    # AMEND SENTENCE operations (partial modification)
    elif 'amend the second sentence to read' in text_lower or 'amend the first sentence to read' in text_lower:
        sec, new = parse_amend_sentence(text)
        if sec and new:
            operation = OperationType.MODIFY_TEXT
            target_section = normalize_section_number(sec, code)
            new_text = new
            confidence = 0.80
            notes.append("Partial sentence modification - needs context")
        else:
            notes.append("Could not parse sentence amendment")
            confidence = 0.3

    # APPEND operations
    elif 'add to the end' in text_lower or 'adding at the end' in text_lower or 'amend by adding' in text_lower or 'insert at the end of this section' in text_lower:
        sec, content = parse_append_instruction(text)
        if sec and content:
            operation = OperationType.APPEND
            target_section = normalize_section_number(sec, code)
            new_text = content
            confidence = 0.85
        else:
            notes.append("Could not parse append instruction")
            confidence = 0.3

    # SIMPLE INSERT operations (insert specific text)
    elif re.search(r'insert\s+["\'\"\"]', text_lower) or 'insert in the [' in text_lower or 'insert a second paragraph' in text_lower or 'insert a new paragraph' in text_lower or 'add the definition' in text_lower:
        sec, content = parse_simple_insert(text)
        if sec and content:
            operation = OperationType.INSERT_AFTER
            target_section = normalize_section_number(sec, code)
            new_text = content
            confidence = 0.80
            notes.append("Simple insertion")
        else:
            notes.append("Could not parse simple insert")
            confidence = 0.3

    # INSERT AFTER operations
    elif 'insert the following after' in text_lower or 'add the following after' in text_lower or re.search(r'insert after the (first|second|third)?\s*(sentence|paragraph)', text_lower) or 'add to the end of the' in text_lower:
        sec, content = parse_insert_after(text)
        if sec and content:
            operation = OperationType.INSERT_AFTER
            target_section = normalize_section_number(sec, code)
            new_text = content
            confidence = 0.85
        else:
            notes.append("Could not parse insert-after instruction")
            confidence = 0.3

    # RETITLE operations
    elif 'retitle to read:' in text_lower:
        operation = OperationType.RETITLE
        # Extract new title - stop at comma or "and change"
        match = re.search(r'retitle\s+to\s+read:\s*["\']?([^,]+?)(?:,|\s+and\s+change|["\']?\s*$)', text, re.IGNORECASE)
        if match:
            target_title = match.group(1).strip()
            confidence = 0.85
            if 'and change' in text_lower:
                notes.append("Has additional changes after retitle - partial parse")
        else:
            notes.append("Could not extract new title")
            confidence = 0.3

    # ADOPT operations (appendices, etc.)
    elif 'adopt' in text_lower and ('appendix' in text_lower or 'appendices' in text_lower):
        operation = OperationType.ADOPT
        # Extract what's being adopted
        match = re.search(r'adopt\s+(?:Appendices?|appendices?)\s+([A-Z,\s]+)', text, re.IGNORECASE)
        if match:
            new_text = f"Adopt: {match.group(1).strip()}"
            confidence = 0.80
        else:
            notes.append("Could not parse adoption details")
            confidence = 0.3

    # TABLE modifications
    elif 'table' in text_lower and ('insert' in text_lower or 'change' in text_lower):
        operation = OperationType.MANUAL_REVIEW
        notes.append("Table modification requires manual review")
        confidence = 0.2

    # Default: mark for manual review
    else:
        notes.append("Could not determine operation type - manual review required")
        confidence = 0.1

    # Normalize section if still using original
    if target_section == section:
        target_section = normalize_section_number(section, code)

    return ParsedAmendment(
        code=code,
        amendment_number=number,
        operation=operation,
        target_section=target_section,
        target_title=target_title,
        new_text=new_text,
        old_text=old_text,
        page=page,
        original_instruction=text,
        confidence=confidence,
        notes=notes
    )


def parse_all_amendments(amendments_file: Path) -> dict:
    """Parse all amendments from JSON file."""
    with open(amendments_file, 'r') as f:
        data = json.load(f)

    results = {}

    for code_key, code_data in data.items():
        code_name = code_data['name']
        amendments = code_data['amendments']

        if not amendments:
            continue

        parsed = []
        for amendment in amendments:
            parsed_amendment = parse_single_amendment(amendment, code_key)
            parsed.append({
                'code': parsed_amendment.code,
                'amendment_number': parsed_amendment.amendment_number,
                'operation': parsed_amendment.operation.value,
                'target_section': parsed_amendment.target_section,
                'target_title': parsed_amendment.target_title,
                'new_text': parsed_amendment.new_text,
                'old_text': parsed_amendment.old_text,
                'page': parsed_amendment.page,
                'original_instruction': parsed_amendment.original_instruction,
                'confidence': parsed_amendment.confidence,
                'notes': parsed_amendment.notes
            })

        results[code_key] = {
            'name': code_name,
            'amendments': parsed,
            'statistics': {
                'total': len(parsed),
                'auto_applicable': len([p for p in parsed if p['confidence'] >= 0.75]),
                'needs_review': len([p for p in parsed if p['confidence'] < 0.75]),
                'by_operation': {}
            }
        }

        # Count by operation type
        for p in parsed:
            op = p['operation']
            if op not in results[code_key]['statistics']['by_operation']:
                results[code_key]['statistics']['by_operation'][op] = 0
            results[code_key]['statistics']['by_operation'][op] += 1

    return results


def main():
    """Main function to parse amendments."""
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    amendments_file = project_root / 'data' / 'parsed_amendments.json'
    output_file = project_root / 'data' / 'structured_amendments.json'

    if not amendments_file.exists():
        print(f"Error: {amendments_file} not found")
        return

    print("Parsing amendment instructions...")
    results = parse_all_amendments(amendments_file)

    # Save results
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nResults saved to: {output_file}")

    # Print summary
    print("\n" + "="*70)
    print("AMENDMENT PARSING SUMMARY")
    print("="*70)

    total_auto = 0
    total_review = 0

    for code, data in results.items():
        stats = data['statistics']
        print(f"\n{code} ({data['name']}):")
        print(f"  Total amendments: {stats['total']}")
        print(f"  Auto-applicable (confidence >= 75%): {stats['auto_applicable']}")
        print(f"  Needs manual review: {stats['needs_review']}")

        total_auto += stats['auto_applicable']
        total_review += stats['needs_review']

        if stats['by_operation']:
            print("  Operations:")
            for op, count in sorted(stats['by_operation'].items()):
                print(f"    - {op}: {count}")

    print(f"\n" + "="*70)
    print(f"TOTAL: {total_auto} auto-applicable, {total_review} need manual review")
    print("="*70)


if __name__ == '__main__':
    main()
