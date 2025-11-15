#!/usr/bin/env python3
"""
Apply professional formatting to the building code document.

Transforms the existing markdown document with:
- Shaded amendment boxes
- Professional table formatting
- Enhanced headers
- Margin symbols
- Proper typography
"""

import re
from pathlib import Path


def create_amendment_box(text, section_ref=""):
    """Create a professionally formatted amendment box."""
    # Clean up the text
    text = text.strip()

    # Create box using markdown with HTML/LaTeX
    box = f"""
<div class="amendment-box">

**[COCHISE COUNTY AMENDMENT{' - ' + section_ref if section_ref else ''}]**

{text}

</div>

```{{=latex}}
\\begin{{amendmentbox}}
\\textbf{{[COCHISE COUNTY AMENDMENT{' - ' + section_ref if section_ref else ''}]}}

{text}
\\end{{amendmentbox}}
```
"""
    return box


def format_table_professional(table_text):
    """Format a table with professional styling."""
    lines = table_text.strip().split('\n')

    # Check if it's a markdown table
    if not any('|' in line for line in lines):
        return table_text

    # Add LaTeX table formatting
    formatted = "\n```{=latex}\n"
    formatted += "\\begin{table}[h]\n"
    formatted += "\\centering\n"
    formatted += "\\begin{tabular}{" + "l" * (lines[0].count('|') - 1) + "}\n"
    formatted += "\\toprule\n"

    for i, line in enumerate(lines):
        if '|' in line:
            cells = [cell.strip() for cell in line.split('|')[1:-1]]
            if i == 0:  # Header row
                formatted += " & ".join(f"\\textbf{{{cell}}}" for cell in cells) + " \\\\\n"
                formatted += "\\midrule\n"
            elif '---' not in line:  # Skip separator line
                formatted += " & ".join(cells) + " \\\\\n"

    formatted += "\\bottomrule\n"
    formatted += "\\end{tabular}\n"
    formatted += "\\end{table}\n"
    formatted += "```\n"

    # Keep markdown version for compatibility
    formatted += "\n" + table_text + "\n"

    return formatted


def add_margin_symbols(text):
    """Add margin symbols for amendments."""
    # Add LaTeX margin markers
    text = re.sub(
        r'(\[COCHISE COUNTY AMENDMENT\])',
        r'```{=latex}\n\\amendmentmarker\n```\n\1',
        text
    )
    return text


def enhance_section_headers(text):
    """Enhance section numbering and headers."""
    # Add proper formatting to section headers
    # Match patterns like "SECTION 101" or "Section 101.1"
    text = re.sub(
        r'^(SECTION\s+\d+)$',
        r'\\clearpage\n\n# \1\n',
        text,
        flags=re.MULTILINE
    )

    # Format subsection headers
    text = re.sub(
        r'^(\d+\.\d+(?:\.\d+)*)\s+(.+)$',
        r'### \1 \2',
        text,
        flags=re.MULTILINE
    )

    return text


def create_enhanced_title_page():
    """Create professional title page content."""
    return """---
title: ""
---

\\customtitlepage

\\clearpage

# IMPORTANT DISCLAIMERS

## Official Authority

**This is an UNOFFICIAL reference document created for personal use only.**

In case of any discrepancy between this document and official hard copies maintained by
Cochise County Development Services, the official hard copies shall govern.

## Copyright Notice

- **Base Code:** The 2015 International Building Code is © International Code Council, Inc.
  Content extracted from ICC Digital Codes free viewer for personal reference only.

- **Local Amendments:** Cochise County amendments are public domain as government documents.

- **Fair Use:** This compilation is created under fair use for personal, non-commercial reference.

## Verification Required

Always verify current code adoptions before beginning any project:

**Cochise County Development Services**

- Address: 1415 Melody Lane, Building F, Bisbee, AZ 85603
- Phone: (520) 432-9300
- Email: developmentservices@cochise.az.gov
- Website: www.cochise.az.gov/211/Building-Safety

## Professional Advice

For complex projects, engage licensed professionals (architects, engineers, contractors)
to ensure code compliance. Building Officials serve as final authority on code interpretation.

## Updates

Building codes are updated periodically. This document reflects codes as adopted in
August 2021. County officials have indicated discussions about updating to 2024 standards.

\\clearpage

# HOW TO USE THIS DOCUMENT

## Document Organization

This document combines the 2015 International Building Code with Cochise County local
amendments using professional formatting standards:

1. **Base code chapters** appear with standard formatting
2. **County amendments** appear in shaded boxes with margin symbols
3. **Cross-references** are hyperlinked for easy navigation

## Reading Markers

- **[BASE CODE]** = Text from 2015 IBC
- **Shaded boxes** = Cochise County local amendments
- **Margin lines** = Quick visual indication of amendments

## Precedence Rules

When amendments conflict with base code, **the amendment prevails**.

\\clearpage
"""


def create_symbol_key():
    """Create symbol and notation key."""
    return """# SYMBOL AND NOTATION KEY

## Document Symbols

| Symbol | Meaning |
|--------|---------|
| **[BASE CODE]** | Text from 2015 International Building Code |
| **Shaded Box** | Cochise County local amendment |
| **Margin Line** | Amendment indicator |
| **[A]** | Administrative provision |
| **[F]** | Fire safety provision |
| **[BS]** | Building and structural provision |

## Cross-Reference Format

- "See Section 105.2" - Reference to another section
- "See also IFC Section 903.2" - Reference to International Fire Code
- Blue text indicates hyperlinks (PDF version)

## Amendment Notation

Amendments are clearly marked with:
1. Shaded background boxes
2. Vertical lines in margins
3. Bold headers indicating amendment source
4. Section references showing what is modified

\\clearpage
"""


def process_document(input_file, output_file):
    """Process the document and apply professional formatting."""
    print(f"Reading {input_file}...")

    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    print("Applying professional formatting...")

    # Split into sections for processing
    sections = content.split('\n# ')
    processed_sections = []

    for i, section in enumerate(sections):
        if i == 0:
            # First section (before first #) - handle specially
            if section.strip():
                processed_sections.append(section)
            continue

        # Re-add the # that was removed by split
        section = '# ' + section

        # Check if this is an amendment section
        if '[COCHISE COUNTY AMENDMENT]' in section:
            # Extract amendment content
            lines = section.split('\n')
            header = lines[0]
            content_lines = lines[1:]
            content_text = '\n'.join(content_lines)

            # Find section reference if available
            section_match = re.search(r'Section\s+([\d.]+)', content_text)
            section_ref = section_match.group(1) if section_match else ""

            # Create professional amendment box
            formatted = create_amendment_box(content_text, section_ref)
            processed_sections.append(formatted)
        else:
            # Process regular sections
            section = enhance_section_headers(section)
            processed_sections.append(section)

    # Reassemble document
    formatted_content = '\n\n'.join(processed_sections)

    # Add title page and front matter
    final_content = create_enhanced_title_page()
    final_content += create_symbol_key()
    final_content += formatted_content

    # Apply margin symbols
    final_content = add_margin_symbols(final_content)

    # Write output
    print(f"Writing {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(final_content)

    print("✓ Professional formatting applied successfully")

    # Report statistics
    amendment_count = final_content.count('[COCHISE COUNTY AMENDMENT]')
    chapter_count = final_content.count('# CHAPTER')

    print(f"\nDocument Statistics:")
    print(f"  Chapters: {chapter_count}")
    print(f"  Amendments formatted: {amendment_count}")
    print(f"  Total length: {len(final_content):,} characters")


def main():
    """Main processing function."""
    input_file = Path('Cochise_County_Building_Code_2015_IBC.md')
    output_file = Path('Cochise_County_Building_Code_2015_IBC_Professional.md')

    if not input_file.exists():
        print(f"Error: {input_file} not found")
        return 1

    process_document(input_file, output_file)

    print(f"\n✓ Professional document created: {output_file}")
    print(f"\nNext step: Generate PDF with:")
    print(f"  pandoc {output_file} -o Cochise_County_Building_Code_2015_IBC_Professional.pdf \\")
    print(f"         --metadata-file=professional_template.yaml \\")
    print(f"         --pdf-engine=xelatex \\")
    print(f"         --toc --toc-depth=4")

    return 0


if __name__ == '__main__':
    exit(main())
