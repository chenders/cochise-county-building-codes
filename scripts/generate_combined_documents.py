#!/usr/bin/env python3
"""
Generate combined building code documents with base code and Cochise County amendments.

Creates markdown documents for each code type showing:
- Original base code sections
- Amendment instructions from Cochise County
- Clear visual separation between base and local requirements
"""

import json
from pathlib import Path
from datetime import datetime


def load_json(filepath):
    """Load JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_code_mapping():
    """Map code abbreviations to their section files and full names."""
    return {
        'IBC': {
            'file': 'ibc_sections.json',
            'name': 'International Building Code',
            'version': '2015',
        },
        'IRC': {
            'file': 'irc_sections.json',
            'name': 'International Residential Code',
            'version': '2015',
        },
        'IPC': {
            'file': 'ipc_sections.json',
            'name': 'International Plumbing Code',
            'version': '2015',
        },
        'IMC': {
            'file': 'imc_sections.json',
            'name': 'International Mechanical Code',
            'version': '2015',
        },
        'IEBC': {
            'file': 'iebc_sections.json',
            'name': 'International Existing Building Code',
            'version': '2015',
        },
        'IFC': {
            'file': 'ifc_sections.json',
            'name': 'International Fire Code',
            'version': '2015',
        },
        'IECC': {
            'file': 'iecc_sections.json',
            'name': 'International Energy Conservation Code',
            'version': '2012',
        },
        'IFGC': {
            'file': 'ifgc_sections.json',
            'name': 'International Fuel Gas Code',
            'version': '2015',
        },
        'ISPSC': {
            'file': 'ispsc_sections.json',
            'name': 'International Swimming Pool and Spa Code',
            'version': '2015',
        },
        'NEC': {
            'file': 'nec_sections.json',
            'name': 'National Electrical Code (NFPA 70)',
            'version': '2014',
        },
        'TINY': {
            'file': 'tiny_sections.json',
            'name': '2018 IRC Appendix Q (Tiny Houses)',
            'version': '2018',
        },
    }


def normalize_section(section):
    """Normalize section numbers for matching."""
    # Remove leading R for IRC sections
    s = section.strip()
    if s.startswith('R'):
        s = s[1:]
    # Remove parentheses for subsections like 903.2.7(2)
    s = s.replace('(', '.').replace(')', '')
    return s


def find_base_section(section_num, base_sections):
    """Find the base code section that matches or contains the amendment section."""
    # Clean up section number - remove parenthetical suffixes like (1), (2)
    clean_section = section_num
    if '(' in section_num:
        clean_section = section_num.split('(')[0]

    # Build list of variations to try
    variations = [
        section_num,              # Original: R301.2(1)
        clean_section,            # Without parens: R301.2
    ]

    # Add R-prefix variations (for IRC sections without R)
    if not section_num.startswith('R') and not section_num.startswith('E') and not section_num.startswith('C'):
        variations.append(f'R{section_num}')        # Add R: R105.2
        variations.append(f'R{clean_section}')      # Add R without parens: R606.11

    # Add AQ-prefix variations (for TINY/Appendix Q sections)
    if not section_num.startswith('AQ'):
        variations.append(f'AQ{section_num}')       # Add AQ: AQ101.1
        variations.append(f'AQ{clean_section}')     # Add AQ without parens

    # Remove R-prefix variations
    if section_num.startswith('R'):
        variations.append(section_num[1:])          # Remove R: 301.2(1)
        variations.append(clean_section[1:] if clean_section.startswith('R') else clean_section)

    # Remove AQ-prefix variations
    if section_num.startswith('AQ'):
        variations.append(section_num[2:])          # Remove AQ: 101.1
        variations.append(clean_section[2:] if clean_section.startswith('AQ') else clean_section)

    # Try each variation
    for var in variations:
        if var in base_sections:
            return var, base_sections[var]

    # Try parent section matching (e.g., 406.3.4.1 -> 406.3.4)
    # Do this for each variation
    for var in variations:
        parts = var.split('.')
        while len(parts) > 1:
            parts = parts[:-1]
            parent = '.'.join(parts)
            if parent in base_sections:
                return parent, base_sections[parent]
            # Also try with R prefix added
            if not parent.startswith('R') and not parent.startswith('E'):
                if f'R{parent}' in base_sections:
                    return f'R{parent}', base_sections[f'R{parent}']

    return None, None


def generate_code_document(code_abbrev, code_info, amendments, base_sections, output_dir):
    """Generate a combined document for a single code type."""
    doc_lines = []

    # Header
    doc_lines.append(f"# Cochise County {code_info['name']}")
    doc_lines.append(f"**Base Code:** {code_info['version']} Edition")
    doc_lines.append(f"**Local Amendments:** Resolution 21-15")
    doc_lines.append(f"**Generated:** {datetime.now().strftime('%B %d, %Y')}")
    doc_lines.append("")
    doc_lines.append("---")
    doc_lines.append("")

    # Introduction
    doc_lines.append("## About This Document")
    doc_lines.append("")
    doc_lines.append("This document combines the base International Code with Cochise County's local amendments.")
    doc_lines.append("Sections are organized by amendment, showing:")
    doc_lines.append("- **Original Code Text** (from ICC Digital Codes)")
    doc_lines.append("- **Cochise County Amendment** (from Resolution 21-15)")
    doc_lines.append("")
    doc_lines.append("> **IMPORTANT:** Local amendments supersede the base code. Always apply the amendment instructions.")
    doc_lines.append("")
    doc_lines.append("---")
    doc_lines.append("")

    # Table of Contents
    doc_lines.append("## Table of Contents")
    doc_lines.append("")
    for i, amendment in enumerate(amendments, 1):
        section = amendment.get('section', 'Unknown')
        doc_lines.append(f"{i}. [Section {section}](#section-{section.lower().replace('.', '').replace('(', '').replace(')', '')})")
    doc_lines.append("")
    doc_lines.append("---")
    doc_lines.append("")

    # Process each amendment
    doc_lines.append("## Amended Sections")
    doc_lines.append("")

    for amendment in amendments:
        section = amendment.get('section', 'Unknown')
        amendment_text = amendment.get('text', '')
        amendment_num = amendment.get('number', '?')

        # Section header
        anchor = section.lower().replace('.', '').replace('(', '').replace(')', '')
        doc_lines.append(f"### Section {section}")
        doc_lines.append(f"<a name=\"section-{anchor}\"></a>")
        doc_lines.append("")

        # Find base code section
        base_key, base_text = find_base_section(section, base_sections)

        # Original base code
        doc_lines.append("#### Original Base Code")
        doc_lines.append("")
        if base_text and not base_text.startswith('['):
            # Clean up the base text
            cleaned_text = base_text.strip()
            if len(cleaned_text) > 2000:
                cleaned_text = cleaned_text[:2000] + "\n\n*[Text truncated for brevity]*"
            doc_lines.append("```")
            doc_lines.append(cleaned_text)
            doc_lines.append("```")
        else:
            doc_lines.append("*Base code section not available - see ICC Digital Codes*")
        doc_lines.append("")

        # Cochise County Amendment
        doc_lines.append("#### Cochise County Amendment")
        doc_lines.append(f"**Amendment #{amendment_num}**")
        doc_lines.append("")
        doc_lines.append("> " + amendment_text.replace('\n', '\n> '))
        doc_lines.append("")

        # Separator
        doc_lines.append("---")
        doc_lines.append("")

    # Footer
    doc_lines.append("## References")
    doc_lines.append("")
    doc_lines.append(f"- Base Code: {code_info['name']} {code_info['version']} Edition")
    doc_lines.append("- Local Amendments: Cochise County Resolution 21-15")
    doc_lines.append("- ICC Digital Codes: https://codes.iccsafe.org")
    doc_lines.append("- Cochise County Municipal Code: https://cochisecounty.municipalcodeonline.com")
    doc_lines.append("")
    doc_lines.append("---")
    doc_lines.append("")
    doc_lines.append("*This document is for reference purposes. Always verify requirements with the Building Safety Division.*")

    # Write document
    output_file = output_dir / f"Cochise_County_{code_abbrev}_{code_info['version']}.md"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(doc_lines))

    return output_file


def generate_summary_document(code_mapping, amendments_data, output_dir):
    """Generate a summary document listing all codes and amendment counts."""
    doc_lines = []

    doc_lines.append("# Cochise County Building Codes - Complete Reference")
    doc_lines.append(f"**Generated:** {datetime.now().strftime('%B %d, %Y')}")
    doc_lines.append("")
    doc_lines.append("---")
    doc_lines.append("")

    doc_lines.append("## Overview")
    doc_lines.append("")
    doc_lines.append("Cochise County has adopted the following building codes with local amendments:")
    doc_lines.append("")

    doc_lines.append("| Code | Version | Amendments | Document |")
    doc_lines.append("|------|---------|------------|----------|")

    for code_abbrev, code_info in code_mapping.items():
        if code_abbrev in amendments_data:
            num_amendments = len(amendments_data[code_abbrev].get('amendments', []))
            doc_file = f"Cochise_County_{code_abbrev}_{code_info['version']}.md"
            doc_lines.append(f"| {code_abbrev} | {code_info['version']} | {num_amendments} | [{doc_file}]({doc_file}) |")
        elif code_abbrev in ['NEC', 'TINY']:
            # Special codes
            doc_lines.append(f"| {code_abbrev} | {code_info['version']} | See document | [Special Code] |")

    doc_lines.append("")
    doc_lines.append("## Important Notes")
    doc_lines.append("")
    doc_lines.append("1. **Local amendments supersede base codes** - Always check for Cochise County modifications")
    doc_lines.append("2. **NEC 2014** - National Electrical Code requires separate access through NFPA")
    doc_lines.append("3. **TINY (2018 IRC Appendix Q)** - Special provisions for tiny houses 400 sq ft or less")
    doc_lines.append("4. **Energy Code** - Uses 2012 IECC (not 2015)")
    doc_lines.append("")

    doc_lines.append("## Contact Information")
    doc_lines.append("")
    doc_lines.append("**Cochise County Development Services**")
    doc_lines.append("- Address: 1415 Melody Lane, Building F, Bisbee, AZ 85603")
    doc_lines.append("- Phone: 520-432-9300")
    doc_lines.append("- Email: developmentservices@cochise.az.gov")
    doc_lines.append("- Building Official: Paul Esparza (pesparza@cochise.az.gov)")
    doc_lines.append("")

    output_file = output_dir / "Cochise_County_Building_Codes_Index.md"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(doc_lines))

    return output_file


def main():
    """Generate combined documents for all codes."""
    print("Cochise County Combined Building Code Document Generator")
    print("=" * 60)

    script_dir = Path(__file__).parent
    data_dir = script_dir.parent / 'data'
    output_dir = script_dir.parent / 'output' / 'combined_codes'
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load parsed amendments
    amendments_file = data_dir / 'parsed_amendments.json'
    print(f"Loading amendments from: {amendments_file}")
    amendments_data = load_json(amendments_file)

    # Get code mapping
    code_mapping = get_code_mapping()

    # Process each code type
    generated_files = []

    for code_abbrev in amendments_data:
        if code_abbrev not in code_mapping:
            print(f"  Skipping unknown code: {code_abbrev}")
            continue

        code_info = code_mapping[code_abbrev]
        amendments = amendments_data[code_abbrev].get('amendments', [])

        if not amendments:
            print(f"  {code_abbrev}: No amendments found")
            continue

        # Load base code sections
        base_file = data_dir / code_info['file']
        if base_file.exists():
            base_sections = load_json(base_file)
            print(f"  {code_abbrev}: {len(amendments)} amendments, {len(base_sections)} base sections")
        else:
            base_sections = {}
            print(f"  {code_abbrev}: {len(amendments)} amendments (no base sections file)")

        # Generate combined document
        output_file = generate_code_document(
            code_abbrev, code_info, amendments, base_sections, output_dir
        )
        generated_files.append(output_file)
        print(f"    -> Generated: {output_file.name}")

    # Generate summary/index document
    print("\nGenerating index document...")
    summary_file = generate_summary_document(code_mapping, amendments_data, output_dir)
    generated_files.append(summary_file)
    print(f"  -> Generated: {summary_file.name}")

    # Summary
    print(f"\n{'=' * 60}")
    print(f"Generated {len(generated_files)} documents in: {output_dir}")
    for f in generated_files:
        print(f"  - {f.name}")


if __name__ == '__main__':
    main()
