#!/usr/bin/env python3
"""
Generate NEC document with Cochise County amendments applied inline.
Note: NEC 2014 base text not available via ICC Digital Codes (NFPA publication)
"""

import json
import re
from pathlib import Path
from datetime import datetime


def load_data():
    """Load structured amendments."""
    script_dir = Path(__file__).parent
    amendments_file = script_dir.parent / 'data' / 'structured_amendments.json'
    with open(amendments_file) as f:
        amendments_data = json.load(f)
    return amendments_data


def generate_nec_document():
    """Generate NEC document with amendments."""
    amendments_data = load_data()

    nec_data = amendments_data.get('NEC', {})
    if not nec_data:
        print("No NEC amendments found")
        return

    amendments = nec_data.get('amendments', [])

    # Group amendments by article
    amendments_by_article = {}
    for amendment in amendments:
        article = amendment.get('target_section', '')
        if article:
            if article not in amendments_by_article:
                amendments_by_article[article] = []
            amendments_by_article[article].append(amendment)

    # Build document
    doc_lines = [
        "# 2014 National Electrical Code (NFPA 70)",
        "## with Cochise County Amendments Applied",
        "",
        f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*",
        "",
        "---",
        "",
        "## About This Document",
        "",
        "This document presents Cochise County amendments to the 2014 National Electrical Code.",
        "",
        "**Note:** The NEC base code text is copyrighted by NFPA and not freely available online.",
        "Only the amendment modifications are shown below.",
        "",
        "**Key Cochise County NEC Amendments:**",
        "- GFCI protection for dwelling unit dishwashers",
        "- GFCI protection for kitchen areas in other than dwelling units",
        "- Garage door opener receptacles required",
        "- AFCI protection requirements",
        "- Service disconnect location and mounting requirements",
        "- Ground rod requirements (minimum 10-foot depth)",
        "- Electrical inspection requirements",
        "",
        "---",
        "",
    ]

    # Organize by article number
    def sort_key(article):
        # Extract first number from article
        match = re.match(r'(\d+)', article)
        if match:
            return int(match.group(1))
        return 999

    sorted_articles = sorted(amendments_by_article.keys(), key=sort_key)

    current_chapter = None
    for article in sorted_articles:
        # Determine chapter
        match = re.match(r'(\d+)', article)
        if match:
            article_num = int(match.group(1))
            chapter = article_num // 100 * 100
            if chapter != current_chapter:
                current_chapter = chapter
                chapter_name = {
                    200: "Chapter 2: Wiring and Protection",
                    400: "Chapter 4: Equipment for General Use",
                }.get(chapter, f"Article {chapter}xx")
                doc_lines.append(f"## {chapter_name}")
                doc_lines.append("")

        doc_lines.append(f"### Article {article}")
        doc_lines.append("")

        for amendment in amendments_by_article[article]:
            amendment_num = amendment.get('amendment_number', '?')
            operation = amendment.get('operation', 'manual_review')
            confidence = amendment.get('confidence', 0)
            new_text = amendment.get('new_text', '')
            old_text = amendment.get('old_text', '')
            original = amendment.get('original_instruction', '')

            doc_lines.append(f"> **COCHISE COUNTY AMENDMENT #{amendment_num}**")
            doc_lines.append(f"> Operation: `{operation}` | Confidence: {confidence:.0%}")
            doc_lines.append("")

            if operation == 'replace':
                doc_lines.append("**REPLACEMENT TEXT:**")
                doc_lines.append("")
                doc_lines.append(new_text)
            elif operation == 'append':
                doc_lines.append("**APPENDED TEXT:**")
                doc_lines.append("")
                doc_lines.append(new_text)
            elif operation == 'insert_after':
                doc_lines.append("**INSERTED TEXT:**")
                doc_lines.append("")
                doc_lines.append(new_text)
            elif operation == 'modify_text':
                doc_lines.append("**TEXT MODIFICATION:**")
                doc_lines.append(f"- Find: `{old_text}`")
                doc_lines.append(f"- Replace with: `{new_text}`")
            elif operation == 'delete_word':
                doc_lines.append(f"**DELETE:** `{old_text}`")
            else:
                doc_lines.append("**MANUAL REVIEW REQUIRED**")
                doc_lines.append("")
                doc_lines.append(f"Original instruction: {original}")

            doc_lines.append("")

        doc_lines.append("---")
        doc_lines.append("")

    # Add summary
    doc_lines.extend([
        "## Amendment Application Summary",
        "",
        f"Total NEC amendments: {len(amendments)}",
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
    output_file = script_dir.parent / 'output' / 'NEC_2014_Cochise_County_Amendments.md'

    with open(output_file, 'w') as f:
        f.write('\n'.join(doc_lines))

    print(f"Document generated: {output_file}")
    print(f"Total articles with amendments: {len(amendments_by_article)}")
    print(f"Total amendments applied: {len(amendments)}")


if __name__ == '__main__':
    generate_nec_document()
