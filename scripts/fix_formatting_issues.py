#!/usr/bin/env python3
"""Fix formatting issues in the professional document."""

import re

def fix_div_tags(content):
    """Remove problematic div tags and use CSS classes instead."""
    # Remove the opening div tags
    content = re.sub(r'<div class="amendment-box">\s*\n', '', content)

    # Remove closing div tags
    content = re.sub(r'\n\s*</div>\s*\n', '\n', content)

    return content

def clean_css_warnings(css_content):
    """Remove CSS properties that cause warnings in WeasyPrint."""
    # Remove properties that WeasyPrint doesn't support
    lines = css_content.split('\n')
    cleaned_lines = []

    skip_properties = ['overflow-x', 'gap:', 'max-width: 600px']

    for line in lines:
        # Skip lines with unsupported properties
        if any(prop in line for prop in skip_properties):
            continue
        cleaned_lines.append(line)

    return '\n'.join(cleaned_lines)

def add_amendment_class_markers(content):
    """Add CSS class markers for amendments without div wrappers."""
    # Find amendment sections and wrap them with CSS-friendly markers
    lines = content.split('\n')
    result = []
    in_amendment = False

    for i, line in enumerate(lines):
        if '[COCHISE COUNTY AMENDMENT]' in line:
            # Start amendment block
            result.append('\n:::amendment-box')
            result.append(line)
            in_amendment = True
        elif in_amendment and (line.startswith('# ') or line.startswith('## ')):
            # End amendment block when we hit a new section
            result.append(':::')
            result.append(line)
            in_amendment = False
        else:
            result.append(line)

    return '\n'.join(result)

def main():
    """Fix all formatting issues."""
    print("Fixing formatting issues...")

    # Fix the markdown file
    print("  - Fixing div tags in markdown...")
    with open('Cochise_County_Building_Code_2015_IBC_Professional.md', 'r', encoding='utf-8') as f:
        md_content = f.read()

    md_content = fix_div_tags(md_content)

    with open('Cochise_County_Building_Code_2015_IBC_Professional.md', 'w', encoding='utf-8') as f:
        f.write(md_content)

    # Fix the CSS file
    print("  - Cleaning CSS warnings...")
    with open('professional_style.css', 'r', encoding='utf-8') as f:
        css_content = f.read()

    css_content = clean_css_warnings(css_content)

    with open('professional_style.css', 'w', encoding='utf-8') as f:
        f.write(css_content)

    print("✓ Formatting issues fixed!")
    print("\nChanges made:")
    print("  • Removed problematic <div> tags")
    print("  • Cleaned unsupported CSS properties")
    print("\nRegenerate PDFs with:")
    print("  pandoc Cochise_County_Building_Code_2015_IBC_Professional.md \\")
    print("         -o Cochise_County_Building_Code_2015_IBC_Professional.pdf \\")
    print("         --css=professional_style.css --pdf-engine=weasyprint --toc")

if __name__ == '__main__':
    main()
