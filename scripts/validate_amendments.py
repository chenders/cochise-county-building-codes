#!/usr/bin/env python3
"""
Validate all 124 amendments against base code sections.
Identifies missing sections and match rates for each code.
"""

import json
from pathlib import Path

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
            return var, True

    # Try parent section matching (e.g., 406.3.4.1 -> 406.3.4)
    for var in variations:
        parts = var.split('.')
        while len(parts) > 1:
            parts = parts[:-1]
            parent = '.'.join(parts)
            if parent in base_sections:
                return parent, True
            # Try with R-prefix for parent
            if not parent.startswith('R') and not parent.startswith('E') and not parent.startswith('C'):
                if f'R{parent}' in base_sections:
                    return f'R{parent}', True

    return None, False


def validate_code(code_key, amendments, base_sections_file):
    """Validate a single code's amendments against its base sections."""
    results = {
        'total_amendments': len(amendments),
        'matched': 0,
        'unmatched': 0,
        'unknown': 0,
        'missing_sections': [],
        'unknown_sections': [],
        'has_base_code': False
    }

    # Check if base code file exists
    if not base_sections_file.exists():
        results['missing_sections'] = [a['section'] for a in amendments]
        results['unmatched'] = len(amendments)
        return results

    # Load base sections
    with open(base_sections_file) as f:
        base_data = json.load(f)

    # Check if base code has actual content (not just placeholders)
    has_content = False
    content_count = 0
    for section, data in base_data.items():
        if isinstance(data, dict):
            content = data.get('content', '')
        else:
            content = str(data)

        # Check if content is real (not placeholder text)
        if content and 'not available' not in content.lower() and 'not found' not in content.lower() and len(content.strip()) > 20:
            content_count += 1

    # If more than half have real content, we have base code data
    has_content = content_count > len(base_data) / 2

    results['has_base_code'] = has_content
    results['sections_with_content'] = content_count
    results['total_base_sections'] = len(base_data)

    # Validate each amendment
    for amendment in amendments:
        section = amendment['section']

        if section == 'Unknown':
            results['unknown'] += 1
            results['unknown_sections'].append(amendment['text'][:100])
            continue

        matched_section, found = find_base_section(section, base_data)

        if found:
            # Check if matched section has content
            section_data = base_data[matched_section]
            if isinstance(section_data, dict):
                content = section_data.get('content', '')
                if 'not available' in content.lower() or content.strip() == '':
                    results['unmatched'] += 1
                    results['missing_sections'].append(section)
                else:
                    results['matched'] += 1
            else:
                results['matched'] += 1
        else:
            results['unmatched'] += 1
            results['missing_sections'].append(section)

    return results


def main():
    # Load amendments
    amendments_file = Path('data/parsed_amendments.json')
    with open(amendments_file) as f:
        all_amendments = json.load(f)

    # Code to file mapping
    code_files = {
        'IBC': 'ibc_sections.json',
        'IRC': 'irc_sections.json',
        'IPC': 'ipc_sections.json',
        'IMC': 'imc_sections.json',
        'NEC': 'nec_sections.json',
        'IEBC': 'iebc_sections.json',
        'IFC': 'ifc_sections.json',
        'IECC': 'iecc_sections.json',
        'IFGC': 'ifgc_sections.json',
        'ISPSC': 'ispsc_sections.json',
        'TINY': 'tiny_sections.json'
    }

    print("=" * 70)
    print("AMENDMENT VALIDATION REPORT")
    print("Cochise County Building Code - All 124 Amendments")
    print("=" * 70)
    print()

    total_amendments = 0
    total_matched = 0
    total_unmatched = 0
    total_unknown = 0

    all_results = {}

    # Validate each code
    for code_key, code_data in all_amendments.items():
        amendments = code_data['amendments']
        base_file = Path('data') / code_files.get(code_key, '')

        results = validate_code(code_key, amendments, base_file)
        all_results[code_key] = results

        total_amendments += results['total_amendments']
        total_matched += results['matched']
        total_unmatched += results['unmatched']
        total_unknown += results['unknown']

    # Summary table
    print("MATCH SUMMARY BY CODE")
    print("-" * 80)
    print(f"{'Code':<8} {'Amends':<8} {'Matched':<10} {'Missing':<10} {'Unknown':<10} {'Rate':<10} {'Base Data':<12}")
    print("-" * 80)

    for code_key in ['IBC', 'IRC', 'NEC', 'IPC', 'ISPSC', 'IEBC', 'IMC', 'IFC', 'IECC', 'IFGC', 'TINY']:
        r = all_results[code_key]
        rate = (r['matched'] / r['total_amendments'] * 100) if r['total_amendments'] > 0 else 0

        if r['has_base_code']:
            base_status = f"{r.get('sections_with_content', 0)}/{r.get('total_base_sections', 0)} secs"
        else:
            base_status = "NO DATA"

        print(f"{code_key:<8} {r['total_amendments']:<8} {r['matched']:<10} {r['unmatched']:<10} {r['unknown']:<10} {rate:5.1f}%     {base_status}")

    print("-" * 70)
    overall_rate = (total_matched / total_amendments * 100) if total_amendments > 0 else 0
    print(f"{'TOTAL':<8} {total_amendments:<8} {total_matched:<10} {total_unmatched:<10} {total_unknown:<10} {overall_rate:5.1f}%")
    print()

    # Detailed missing sections
    print("=" * 70)
    print("MISSING SECTION DETAILS")
    print("=" * 70)

    for code_key in ['IBC', 'IRC', 'NEC', 'IPC', 'ISPSC', 'IEBC', 'IMC', 'IFC', 'IECC', 'IFGC', 'TINY']:
        r = all_results[code_key]
        if r['missing_sections'] or r['unknown_sections']:
            print(f"\n{code_key} ({all_amendments[code_key]['name']}):")

            if not r['has_base_code']:
                print("  WARNING: No base code data available (amendments only)")

            if r['missing_sections']:
                print(f"  Missing sections ({len(r['missing_sections'])}):")
                for section in r['missing_sections']:
                    print(f"    - {section}")

            if r['unknown_sections']:
                print(f"  Unknown sections ({len(r['unknown_sections'])}):")
                for text in r['unknown_sections']:
                    print(f"    - {text}...")

    # Recommendations
    print("\n" + "=" * 70)
    print("RECOMMENDATIONS")
    print("=" * 70)

    codes_without_data = [k for k, v in all_results.items() if not v['has_base_code']]
    codes_with_missing = [k for k, v in all_results.items() if v['missing_sections'] and v['has_base_code']]
    codes_with_unknown = [k for k, v in all_results.items() if v['unknown_sections']]

    if codes_without_data:
        print(f"\n1. Extract base code data for: {', '.join(codes_without_data)}")
        print("   These codes have amendments but no ICC base text extracted.")

    if codes_with_missing:
        print(f"\n2. Extract additional sections for: {', '.join(codes_with_missing)}")
        print("   These codes have specific amendment sections not in extracted data.")

    if codes_with_unknown:
        print(f"\n3. Fix unknown section references in: {', '.join(codes_with_unknown)}")
        print("   Amendment parser couldn't extract section numbers.")

    # Calculate overall stats
    print(f"\n" + "=" * 70)
    print("OVERALL STATISTICS")
    print("=" * 70)
    print(f"Total amendments:     {total_amendments}")
    print(f"Matched to base code: {total_matched} ({total_matched/total_amendments*100:.1f}%)")
    print(f"Missing base code:    {total_unmatched} ({total_unmatched/total_amendments*100:.1f}%)")
    print(f"Unknown sections:     {total_unknown} ({total_unknown/total_amendments*100:.1f}%)")

    # Save detailed report
    report_file = Path('data/validation_report.json')
    with open(report_file, 'w') as f:
        json.dump({
            'summary': {
                'total_amendments': total_amendments,
                'matched': total_matched,
                'unmatched': total_unmatched,
                'unknown': total_unknown,
                'match_rate': f"{total_matched/total_amendments*100:.1f}%"
            },
            'by_code': all_results
        }, f, indent=2)

    print(f"\nDetailed report saved to: {report_file}")


if __name__ == '__main__':
    main()
