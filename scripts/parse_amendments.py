#!/usr/bin/env python3
"""Parse Cochise County amendments and organize by code section."""

import re
import json

def parse_amendments(text_file):
    """Parse amendments file and organize by code type and section."""

    with open(text_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split by major code sections
    codes = {
        'IBC': {'name': 'International Building Code', 'amendments': []},
        'IRC': {'name': 'International Residential Code', 'amendments': []},
        'IPC': {'name': 'International Plumbing Code', 'amendments': []},
        'IMC': {'name': 'International Mechanical Code', 'amendments': []},
        'NEC': {'name': 'National Electrical Code', 'amendments': []},
        'IEBC': {'name': 'International Existing Building Code', 'amendments': []},
        'IFC': {'name': 'International Fire Code', 'amendments': []},
        'IECC': {'name': 'International Energy Conservation Code', 'amendments': []},
        'IFGC': {'name': 'International Fuel Gas Code', 'amendments': []},
        'ISPSC': {'name': 'International Swimming Pool and Spa Code', 'amendments': []},
        'TINY': {'name': 'Appendix Q Tiny Houses', 'amendments': []}
    }

    # Detect current code being parsed
    current_code = None
    current_page = 1

    lines = content.split('\n')
    i = 0
    char_pos = 0  # Track character position in content

    while i < len(lines):
        line = lines[i].strip()

        # Detect page markers
        if line.startswith('PAGE '):
            page_match = re.search(r'PAGE (\d+)', line)
            if page_match:
                current_page = int(page_match.group(1))

        # Detect code sections (use char_pos for lookahead, not line index)
        lookahead = content[char_pos:char_pos+500]
        # Check both line and lookahead to handle multi-line headers (e.g., "INTERNATIONAL\nBUILDING CODE")
        if ('BUILDING CODE' in line or 'BUILDING CODE' in lookahead) and 'INTERNATIONAL' in lookahead and '2015' in lookahead and 'RESIDENTIAL' not in lookahead[:100] and 'EXISTING' not in lookahead[:100]:
            current_code = 'IBC'
        elif 'INTERNATIONAL RESIDENTIAL CODE' in line and '2015' in lookahead:
            current_code = 'IRC'
        elif 'INTERNATIONAL PLUMBING CODE' in line and '2015' in lookahead:
            current_code = 'IPC'
        elif 'INTERNATIONAL MECHANICAL CODE' in line and '2015' in lookahead:
            current_code = 'IMC'
        elif 'NATIONAL ELECTRICAL CODE' in line and '2014' in lookahead:
            current_code = 'NEC'
        elif 'INTERNATIONAL EXISTING BUILDING CODE' in line and '2015' in lookahead:
            current_code = 'IEBC'
        elif 'INTERNATIONAL FIRE CODE' in line and '2015' in lookahead:
            current_code = 'IFC'
        elif 'INTERNATIONAL ENERGY CONSERVATION CODE' in line and '2012' in lookahead:
            current_code = 'IECC'
        elif 'INTERNATIONAL FUEL GAS CODE' in line and '2015' in lookahead:
            current_code = 'IFGC'
        elif 'INTERNATIONAL SWIMMING POOL AND SPA CODE' in line and '2015' in lookahead:
            current_code = 'ISPSC'
        elif 'APPENDIX Q TINY HOUSES' in line and '2018' in lookahead:
            current_code = 'TINY'

        # Parse individual amendments (numbered items)
        if current_code and re.match(r'^\d+\.\s+At', line):
            amendment_num = line.split('.')[0]
            amendment_text = line

            # Collect multi-line amendment text
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith('====') and \
                  not re.match(r'^\d+\.\s+At', lines[j].strip()) and \
                  not 'COCHISE COUNTY' in lines[j]:
                amendment_text += '\n' + lines[j]
                j += 1

            # Extract section reference
            # Handle patterns like "At Section 101.1" and "At Section, 110.3.7"
            section_match = re.search(r'At\s+(?:Section[,\s]+|Article\s+|Table\s+)([\d.\w()]+)', amendment_text)
            section_ref = section_match.group(1) if section_match else 'Unknown'

            # Use current_code from header detection (most reliable)
            # Only override for NEC which uses "Article" instead of "Section"
            target_code = current_code
            if 'At Article ' in amendment_text or 'At Article\n' in amendment_text:
                # NEC uses "Article", not "Section"
                target_code = 'NEC'

            codes[target_code]['amendments'].append({
                'number': amendment_num,
                'section': section_ref,
                'text': amendment_text.strip(),
                'page': current_page
            })

            # Update char_pos for all lines we consumed (i through j-1)
            for k in range(i, j):
                char_pos += len(lines[k]) + 1

            i = j  # Skip to line after amendment
            continue  # Don't update char_pos again at bottom of loop

        # Update character position for next iteration
        char_pos += len(lines[i]) + 1  # +1 for newline
        i += 1

    return codes

if __name__ == "__main__":
    amendments = parse_amendments('cochise-local-amendments.txt')

    # Output summary
    print("=" * 80)
    print("COCHISE COUNTY AMENDMENTS SUMMARY")
    print("=" * 80)

    for code_key, code_data in amendments.items():
        if code_data['amendments']:
            print(f"\n{code_data['name']} ({code_key})")
            print(f"  Total amendments: {len(code_data['amendments'])}")
            for amend in code_data['amendments'][:3]:  # Show first 3
                print(f"    {amend['number']}. Section {amend['section']} (Page {amend['page']})")
            if len(code_data['amendments']) > 3:
                print(f"    ... and {len(code_data['amendments']) - 3} more")

    # Save to JSON for later use
    with open('parsed_amendments.json', 'w', encoding='utf-8') as f:
        json.dump(amendments, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Parsed amendments saved to parsed_amendments.json")
