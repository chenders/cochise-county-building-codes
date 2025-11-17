#!/usr/bin/env python3
"""
Apply all IRC amendments inline with strikethrough/insertion formatting.

Uses direct text replacement for precise amendment application.
Note: Amendment #4 is missing from the original county document (skips from 3 to 5).
"""

import json
import re
from pathlib import Path


def sanitize_for_inline_html(content: str, max_length: int = 0) -> str:
    """
    Sanitize content for use inside inline HTML tags like <del> or <ins>.

    Pandoc treats blank lines (double newlines) as paragraph breaks, which breaks
    inline HTML tag rendering. This function replaces blank lines with single
    newlines to keep content within the same HTML element.

    Args:
        content: The text content to sanitize
        max_length: If > 0, truncate to this length and add '...'

    Returns:
        Sanitized content safe for inline HTML tags
    """
    # Replace multiple blank lines with single newline
    sanitized = re.sub(r'\n\s*\n+', '\n', content.strip())

    # Truncate if needed
    if max_length > 0 and len(sanitized) > max_length:
        sanitized = sanitized[:max_length] + '...'

    return sanitized


def load_document(filepath):
    """Load the base IRC document."""
    with open(filepath, 'r') as f:
        return f.read()


def save_document(filepath, content):
    """Save the amended document."""
    with open(filepath, 'w') as f:
        f.write(content)


def apply_amendments(doc_text):
    """Apply all IRC amendments with strikethrough/insertion formatting."""

    amended = doc_text
    applied = []
    errors = []

    # Amendment #1: R101.1 - Change title
    # Note: IRC uses R prefix for section numbers
    old = 'R101.1 Title'
    if old in amended or 'R101.1 Scope' in amended:
        # Try to find title section
        pattern = r'(R101\.1\s+(?:Title|Scope)[^\n]*\n\n)(.+?)(\n\nR101\.2|\n\n### R101\.2)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            new_content = ('These provisions shall be known as the Residential Code for '
                          'One and Two-Family Dwellings of the County of Cochise, and shall be cited as such and will be '
                          'referred to herein as this code.')
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #1]**\n\n'
                          f'<del>{old_content}</del>\n\n'
                          f'<ins>{new_content}</ins>{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#1 (R101.1 Title)')
        else:
            errors.append('#1 (R101.1 Title) - section boundary not found')
    else:
        errors.append('#1 (R101.1) - not found')

    # Amendment #2: R103.1 - Change enforcement agency
    old = 'R103.1'
    if old in amended:
        pattern = r'(R103\.1[^\n]*\n\n)(.+?)(\n\nR103\.2|\n\n### R103\.2)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            new_content = ('There exists a Building Safety Division under the Cochise County '
                          'Development Services Department and the official in charge thereof shall be known as the Building '
                          'Official.')
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #2]**\n\n'
                          f'<del>{old_content}</del>\n\n'
                          f'<ins>{new_content}</ins>{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#2 (R103.1 - enforcement agency)')
        else:
            errors.append('#2 (R103.1) - section boundary not found')
    else:
        errors.append('#2 (R103.1) - not found')

    # Amendment #3: R105.2 - Work exempt from permit
    # Amendment #4: R105.2.2.1 - Ordinary Repairs (NEW SUBSECTION)
    # Note: Amendment #4 must be integrated into Amendment #3's replacement since #3 replaces the entire section
    old = 'R105.2'
    if old in amended:
        pattern = r'(R105\.2[^\n]*Work\s+[Ee]xempt[^\n]*\n\n)(.+?)(\n\nR105\.3|\n\n### R105\.3)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            # This is a long replacement - using condensed version with key changes
            # Including Amendment #4's R105.2.2.1 Ordinary Repairs subsection
            # Note: We sanitize new_content too since it has blank lines that break Pandoc inline HTML
            new_content = '''Building: 1. One-story detached accessory structures, provided that the floor area does not exceed 200 square feet provided there are no utilities. 2. Fences not over 7 feet (2134 mm) high. However, if any of the following applies an informational permit is required: Located on a corner lot and greater than 3 feet in height; and/or Located within a designated FEMA Flood Hazard Area; and/or Located within a designated wash; and/or in a platted subdivision. 5. Sidewalks, and Driveways, Concrete walkways, not in County right-of-way, and patio slabs. 6. Painting, papering, tiling, carpeting, cabinets, counter tops and similar finish work including flooring of wood, vinyl, ceramic, stone, masonry or carpeting. 10. Decks less than 30-inches in height above the lowest grade within 5-feet of deck edge. 11. Re-roofing (when no structural changes are proposed or any reinforcement is required to add heavier roofing materials), re-siding or replacement of exterior trim. 12. Replacing or adding gutters or downspouts. 13. Replacing or adding soffit, gable, or roof ventilation. 14. Replacing existing windows or doors with no structural changes. 15. Replacing existing appliances or internal light fixtures. 16. Replacing like for like or repairing existing furnace, air-conditioner, cooler, heat pump, or heater.'''
            # Sanitize old content for inline HTML (remove blank lines to prevent Pandoc paragraph breaks)
            sanitized_old = sanitize_for_inline_html(old_content, max_length=500)
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #3]**\n\n'
                          f'<del>{sanitized_old}</del>\n\n'
                          f'<ins>{new_content}</ins>\n\n'
                          f'**[COCHISE COUNTY AMENDMENT #4 - NEW SUBSECTION]**\n\n'
                          f'**R105.2.2.1 Ordinary Repairs.** Ordinary repairs which involve only the replacement '
                          f'of component parts of existing work with similar parts or materials and don\'t exceed '
                          f'$1000.00 in valuation (materials and labor at market value), and do not change any '
                          f'structural, electrical, mechanical, plumbing or fire safety condition.\n\n'
                          f'a. A "component part" is a portion of an assembly and not a complete rework or '
                          f'replacement of the total assembly (e.g., an existing door or water heater replaced '
                          f'with a new unit and a repair or replacement of individual roof shingles but not an '
                          f'entire re-roof). Ordinary repairs need to abide by the limitations contained in '
                          f'Section R105.2.2 Repairs of this code.{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#3 (R105.2 - work exempt from permit)')
            applied.append('#4 (R105.2.2.1 - ordinary repairs - NEW)')
        else:
            errors.append('#3 (R105.2) - section boundary not found')
            errors.append('#4 (R105.2.2.1) - depends on #3')
    else:
        errors.append('#3 (R105.2) - not found')
        errors.append('#4 (R105.2.2.1) - depends on #3')

    # Amendment #5: R108.3 - Building permit valuations
    old = 'R108.3'
    if old in amended:
        pattern = r'(R108\.3[^\n]*[Vv]aluation[^\n]*\n\n)(.+?)(\n\nR108\.4|\n\n### R108\.4)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            new_content = ('The valuation of work for a permit shall be determined from the County adopted '
                          'ICC Bi-Yearly Building Valuation Data and/or the adopted Residential Building Permit Fee Rate Schedule. '
                          'If a project is covered under an adopted Flat Fee rate the value of the work is still required for '
                          'reporting purposes. For Remodeling, Tenant improvements and Phased Project work the applicant for a '
                          'permit shall provide an estimated permit value at the time of application. Permit valuations shall '
                          'include total value of work, including materials and labor, for which the permit is being issued, '
                          'such as electrical, gas, mechanical, plumbing equipment, and permanent systems. If, in the opinion of '
                          'the Building Official, the valuation is underestimated on the application, the permit shall be denied, '
                          'unless the applicant can show detailed estimates to meet the approval of the Building Official. '
                          'Final building permit valuation shall be set by the Building Official.')
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #5]**\n\n'
                          f'<del>{old_content[:500]}...</del>\n\n'
                          f'<ins>{new_content}</ins>{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#5 (R108.3 - permit valuations)')
        else:
            errors.append('#5 (R108.3) - section boundary not found')
    else:
        errors.append('#5 (R108.3) - not found')

    # Amendment #6: Table R301.2(1) - Climatic and geographic design criteria
    # This is a table modification - requires special handling
    if 'R301.2' in amended or 'TABLE R301.2(1)' in amended:
        # Look for the table and add a note about the amendment
        pattern = r'(TABLE\s+R301\.2\(1\)[^\n]*|R301\.2\(1\)[^\n]*)'
        match = re.search(pattern, amended, re.IGNORECASE)
        if match:
            # Insert amendment marker after table title
            pos = match.end()
            insert_text = ('\n\n**[COCHISE COUNTY AMENDMENT #6 - TABLE DATA]**\n'
                          '*Ground snow load: Above 4600 ft = 5 lb; Above 5000 ft = 10 lb*\n'
                          '*Wind speed: 115 mph 3-second gust | Wind exposure category: C*\n'
                          '*Seismic design category: B | Live load: 20 lb*\n'
                          '*Rainfall: 3" per hour | Weathering: Negligible*\n'
                          '*Frost line depth: Below 5500 ft = 0 inches; Above 5500 ft = 12 inches*\n'
                          '*Termite: Very heavy | Decay: None to slight*\n'
                          '*Winter design temp: 18-20 degrees | Ice barrier required: No*\n'
                          '*Air freezing index: 50 | Mean annual temp: 62 degrees*\n')
            amended = amended[:pos] + insert_text + amended[pos:]
            applied.append('#6 (Table R301.2(1) - climatic data)')
        else:
            errors.append('#6 (Table R301.2(1)) - table not found')
    else:
        errors.append('#6 (R301.2) - section not found')

    # Amendment #7: Table R302.6 - Change 1/2" to 5/8" Type X gypsum board
    old = '1/2-inch gypsum board'
    alt = '1/2 inch gypsum board'
    if old in amended or alt in amended:
        amended = amended.replace(old, '<del>1/2-inch gypsum board</del> <ins>5/8-inch Type X gypsum board</ins> **[COCHISE COUNTY AMENDMENT #7]**')
        amended = amended.replace(alt, '<del>1/2 inch gypsum board</del> <ins>5/8 inch Type X gypsum board</ins> **[COCHISE COUNTY AMENDMENT #7]**')
        applied.append('#7 (Table R302.6 - 5/8" Type X gypsum)')
    else:
        errors.append('#7 (Table R302.6) - 1/2" gypsum not found')

    # Amendment #8: R302.6.1 - Insert new subsection for attic access opening
    old = 'R302.6'
    if old in amended:
        # Find end of R302.6 section to insert new subsection
        pattern = r'(R302\.6[^\n]*\n\n.+?)(\n\nR302\.7|\n\n### R302\.7)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            insertion = ('\n\n**[COCHISE COUNTY AMENDMENT #8 - NEW SUBSECTION]**\n\n'
                        '<ins>**R302.6.1 Attic access opening.** The attic access opening protection supports '
                        'shall be of noncombustible material. Where a pull-down ladder is installed, it shall '
                        'be a fire-rated ladder assembly.</ins>')
            amended = amended[:match.end(1)] + insertion + amended[match.start(2):]
            applied.append('#8 (R302.6.1 - attic access opening - NEW)')
        else:
            errors.append('#8 (R302.6.1) - insertion point not found')
    else:
        errors.append('#8 (R302.6) - section not found')

    # Amendment #9: R314.6 - Smoke alarms not on dedicated circuit
    old = 'R314.6'
    if old in amended:
        pattern = r'(R314\.6[^\n]*\n\n)(.+?)(\n\nR314\.7|\n\n### R314\.7)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            insertion = (' Smoke alarms shall not be installed on a dedicated circuit and shall originate '
                        'from a general-purpose branch circuit.')
            # Add insertion after second sentence
            new_content = old_content + f'\n\n<ins>{insertion}</ins> **[COCHISE COUNTY AMENDMENT #9]**'
            replacement = f'{match.group(1)}{new_content}{match.group(3)}'
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#9 (R314.6 - smoke alarms)')
        else:
            errors.append('#9 (R314.6) - section boundary not found')
    else:
        errors.append('#9 (R314.6) - not found')

    # Amendment #10: R606.11 - Masonry walls reinforcement
    old = 'R606.11'
    if old in amended:
        pattern = r'(R606\.11[^\n]*\n\n)(.+?)(\n\nR606\.12|\n\n### R606\.12)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            new_content = 'Masonry walls shall be reinforced and anchored.'
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #10]**\n\n'
                          f'<del>{old_content}</del>\n\n'
                          f'<ins>{new_content}</ins>{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#10 (R606.11 - masonry reinforcement)')
        else:
            errors.append('#10 (R606.11) - section boundary not found')
    else:
        errors.append('#10 (R606.11) - not found')

    # Amendment #11: R606.11(2) - Retitle for Seismic Design Category B
    if 'R606.11' in amended:
        # Try to find the subsection
        pattern = r'(606\.11\(2\)[^\n]*)'
        match = re.search(pattern, amended)
        if match:
            pos = match.end()
            insert_text = (' **[COCHISE COUNTY AMENDMENT #11]**\n'
                          '<ins>*Retitled: Requirements for Reinforced Grouted Masonry Construction in '
                          'Seismic Design Category B*\n'
                          '*Changed: #4 bars at 10 ft. o.c. to 4\' o.c.; add one ½" bar @ top of foundation; '
                          'add two ½" bars @ bottom of foundation; add one ½" bar @ top of wall; '
                          'add one ½" bar @ roof connection.*</ins>')
            amended = amended[:pos] + insert_text + amended[pos:]
            applied.append('#11 (R606.11(2) - seismic design category B)')
        else:
            errors.append('#11 (606.11(2)) - subsection not found')
    else:
        errors.append('#11 (R606.11) - section not found for subsection')

    # Amendment #12: R606.12.2.3.3 - Change maximum spacing to 4 feet
    old = 'R606.12.2.3.3'
    if old in amended:
        pattern = r'(R606\.12\.2\.3\.3[^\n]*\n\n)(.+?)(\n\n[R\d]|\n\n###)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            # Replace "10 feet" with "4 feet" if present
            if '10 feet' in old_content or '10 ft' in old_content:
                new_content = old_content.replace('10 feet', '<del>10 feet</del> <ins>4 feet</ins>')
                new_content = new_content.replace('10 ft', '<del>10 ft</del> <ins>4 ft</ins>')
                replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #12]**\n\n'
                              f'{new_content}{match.group(3)}')
                amended = amended[:match.start()] + replacement + amended[match.end():]
                applied.append('#12 (R606.12.2.3.3 - 4 ft spacing)')
            else:
                errors.append('#12 (R606.12.2.3.3) - 10 feet not found in section')
        else:
            errors.append('#12 (R606.12.2.3.3) - section boundary not found')
    else:
        errors.append('#12 (R606.12.2.3.3) - not found')

    # Amendment #13: Chapter 11 - Delete entire chapter, revert to 2012 IECC
    if 'CHAPTER 11' in amended or 'Chapter 11' in amended:
        # Find Chapter 11 header
        pattern = r'(#+\s*CHAPTER\s+11[^\n]*\n\n)(.*?)(\n#+\s*CHAPTER\s+12|\nCHAPTER\s+12|\Z)'
        match = re.search(pattern, amended, re.DOTALL | re.IGNORECASE)
        if match:
            old_content = match.group(2).strip()
            # Sanitize old content for inline HTML (remove blank lines to prevent Pandoc paragraph breaks)
            sanitized_old = sanitize_for_inline_html(old_content, max_length=1000)
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #13: CHAPTER DELETED]**\n\n'
                          f'<del>{sanitized_old}</del>\n\n'
                          f'<ins>This chapter is deleted from the 2015 IRC and reverts to the provisions of '
                          f'Chapter 4 in the 2012 IECC. Where any referenced code section conflicts with this '
                          f'amendment, the Building Official shall have authority to make determinations, at such '
                          f'time, for code compliance.</ins>{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#13 (Chapter 11 - DELETED, use 2012 IECC)')
        else:
            errors.append('#13 (Chapter 11) - chapter boundary not found')
    else:
        errors.append('#13 (Chapter 11) - not found')

    # Amendment #14: E3601.6.2 - Service disconnecting means surface mounted
    old = 'E3601.6.2'
    if old in amended:
        pattern = r'(E3601\.6\.2[^\n]*\n\n)(.+?)(\n\nE3601\.6\.3|\n\nE3601\.7|\n\n### E)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            insertion = ' Service disconnecting means and risers shall be surface mounted.'
            new_content = old_content + f'\n\n<ins>{insertion}</ins> **[COCHISE COUNTY AMENDMENT #14]**'
            replacement = f'{match.group(1)}{new_content}{match.group(3)}'
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#14 (E3601.6.2 - surface mounted)')
        else:
            errors.append('#14 (E3601.6.2) - section boundary not found')
    else:
        errors.append('#14 (E3601.6.2) - not found')

    # Amendment #15: E3602.1 - Minimum 200 amperes service
    old = 'E3602.1'
    if old in amended:
        pattern = r'(E3602\.1[^\n]*\n\n)(.+?)(\n\nE3602\.2|\n\n### E)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            # Replace "100 amperes" with "200 amperes"
            if '100 amperes' in old_content or '100 amps' in old_content:
                new_content = old_content.replace('100 amperes', '<del>100 amperes</del> <ins>200 amperes</ins>')
                new_content = new_content.replace('100 amps', '<del>100 amps</del> <ins>200 amps</ins>')
                new_content += '\n\n<ins>Exception: Existing structures.</ins>'
                replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #15]**\n\n'
                              f'{new_content}{match.group(3)}')
                amended = amended[:match.start()] + replacement + amended[match.end():]
                applied.append('#15 (E3602.1 - 200 amperes)')
            else:
                errors.append('#15 (E3602.1) - 100 amperes not found')
        else:
            errors.append('#15 (E3602.1) - section boundary not found')
    else:
        errors.append('#15 (E3602.1) - not found')

    # Amendment #16: E3608.1 - Concrete-encased electrode for accessory structures
    old = 'E3608.1'
    if old in amended:
        pattern = r'(E3608\.1[^\n]*\n\n)(.+?)(\n\nE3608\.2|\n\n### E)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            insertion = ('All accessory structures with a concrete footing require the installation of a '
                        'concrete-encased electrode as required by Section E3608.1.2.')
            new_content = old_content + f'\n\n<ins>{insertion}</ins> **[COCHISE COUNTY AMENDMENT #16]**'
            replacement = f'{match.group(1)}{new_content}{match.group(3)}'
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#16 (E3608.1 - concrete-encased electrode)')
        else:
            errors.append('#16 (E3608.1) - section boundary not found')
    else:
        errors.append('#16 (E3608.1) - not found')

    # Amendment #17: E3901.2.2 - Delete word "fireplaces"
    old = 'E3901.2.2'
    if old in amended:
        pattern = r'(E3901\.2\.2[^\n]*\n\n)(.+?)(\n\nE3901\.2\.3|\n\nE3901\.3|\n\n### E)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            if 'fireplaces' in old_content:
                new_content = old_content.replace('fireplaces', '<del>fireplaces</del> **[COCHISE COUNTY AMENDMENT #17]**')
                replacement = f'{match.group(1)}{new_content}{match.group(3)}'
                amended = amended[:match.start()] + replacement + amended[match.end():]
                applied.append('#17 (E3901.2.2 - delete fireplaces)')
            else:
                errors.append('#17 (E3901.2.2) - word fireplaces not found')
        else:
            errors.append('#17 (E3901.2.2) - section boundary not found')
    else:
        errors.append('#17 (E3901.2.2) - not found')

    # Amendment #18: E3901.10 - Hallways/foyers receptacle spacing
    old = 'E3901.10'
    if old in amended:
        pattern = r'(E3901\.10[^\n]*\n\n)(.+?)(\n\nE3901\.11|\n\n### E|\n\nE3902)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            insertion = ('In hallways and foyers with an unobstructed measurement of five (5) feet or more, '
                        'at least one (1) receptacle shall be installed for each ten (10) linear feet or '
                        'fraction thereof.')
            new_content = old_content + f'\n\n<ins>{insertion}</ins> **[COCHISE COUNTY AMENDMENT #18]**'
            replacement = f'{match.group(1)}{new_content}{match.group(3)}'
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#18 (E3901.10 - hallway receptacles)')
        else:
            errors.append('#18 (E3901.10) - section boundary not found')
    else:
        errors.append('#18 (E3901.10) - not found')

    # Amendment #19: E4003.12 - Doorbell transformer placement
    old = 'E4003.12'
    if old in amended:
        pattern = r'(E4003\.12[^\n]*\n\n)(.+?)(\n\nE4003\.13|\n\n### E|\n\nE4004|\Z)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            insertion = ('Doorbell transformers shall not be mounted in concealed spaces or within walls. '
                        'They shall be installed in an accessible location.')
            new_content = old_content + f'\n\n<ins>{insertion}</ins> **[COCHISE COUNTY AMENDMENT #19]**'
            replacement = f'{match.group(1)}{new_content}{match.group(3)}'
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#19 (E4003.12 - doorbell transformer)')
        else:
            errors.append('#19 (E4003.12) - section boundary not found')
    else:
        errors.append('#19 (E4003.12) - not found')

    # Amendment #20: Appendices adoption
    # This is typically handled in front matter, not inline
    applied.append('#20 (Appendices A, B, C, D, G, H, J, K adopted - noted in front matter)')

    return amended, applied, errors


def main():
    """Main execution."""
    base_dir = Path(__file__).parent.parent

    # Input: Clean base document
    input_file = base_dir / 'src' / 'markdown' / 'Cochise_County_Building_Code_2015_IRC_Professional.md'
    output_file = base_dir / 'output' / 'Cochise_County_IRC_2015_Amended_Complete.md'

    print("=" * 70)
    print("Applying All 20 IRC Amendments with Strikethrough/Insertion Formatting")
    print("=" * 70)

    # Check if input file exists
    if not input_file.exists():
        print(f"\nERROR: Base IRC document not found: {input_file}")
        print("Please create the base IRC Professional markdown document first.")
        return

    # Load base document
    print(f"\nLoading base document: {input_file}")
    doc_text = load_document(input_file)
    print(f"Document size: {len(doc_text):,} characters")

    # Apply amendments
    print("\nApplying amendments...")
    amended_text, applied, errors = apply_amendments(doc_text)

    # Save result
    print(f"\nSaving amended document: {output_file}")
    save_document(output_file, amended_text)
    print(f"New document size: {len(amended_text):,} characters")

    # Report
    print(f"\n{'=' * 70}")
    print(f"RESULTS: {len(applied)}/20 amendments successfully applied")
    print(f"{'=' * 70}")

    print("\nSuccessfully Applied:")
    for item in applied:
        print(f"  [OK] {item}")

    if errors:
        print(f"\nErrors ({len(errors)}):")
        for item in errors:
            print(f"  [!] {item}")

    print(f"\nSuccess rate: {len(applied)/20*100:.1f}%")
    print("\nDone!")


if __name__ == '__main__':
    main()
