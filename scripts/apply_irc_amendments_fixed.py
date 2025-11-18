#!/usr/bin/env python3
"""
Apply all IRC amendments to the generated markdown document.

This version uses markdown section boundaries (### headers and ---) instead of
trying to find next code section numbers.
"""

import re
from pathlib import Path


def sanitize_for_inline_html(content: str, max_length: int = 0) -> str:
    """Sanitize content for inline HTML tags."""
    sanitized = re.sub(r'\n\s*\n+', '\n', content.strip())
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
    # Pattern: ### R101.1 header followed by content until next ---
    pattern = r'(### R101\.1\s*\n\n)(R101\.1 Title\.\s*\n\n)(.*?)(\n---)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        old_content = match.group(3).strip()
        new_content = ('These provisions shall be known as the Residential Code for '
                      'One and Two-Family Dwellings of the County of Cochise, and shall be cited as such and will be '
                      'referred to herein as this code.')
        replacement = (f'{match.group(1)}{match.group(2)}'
                      f'**[COCHISE COUNTY AMENDMENT #1]**\n\n'
                      f'<del>{sanitize_for_inline_html(old_content)}</del>\n\n'
                      f'<ins>{new_content}</ins>{match.group(4)}')
        amended = amended[:match.start()] + replacement + amended[match.end():]
        applied.append('#1 (R101.1 Title)')
    else:
        errors.append('#1 (R101.1 Title) - section not found')

    # Amendment #2: R103.1 - Change enforcement agency
    pattern = r'(### R103\.1\s*\n\n)(R103\.1 Creation of enforcement agency\.\s*\n\n)(.*?)(\n---)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        old_content = match.group(3).strip()
        new_content = ('There exists a Building Safety Division under the Cochise County '
                      'Development Services Department and the official in charge thereof shall be known as the Building '
                      'Official.')
        replacement = (f'{match.group(1)}{match.group(2)}'
                      f'**[COCHISE COUNTY AMENDMENT #2]**\n\n'
                      f'<del>{sanitize_for_inline_html(old_content)}</del>\n\n'
                      f'<ins>{new_content}</ins>{match.group(4)}')
        amended = amended[:match.start()] + replacement + amended[match.end():]
        applied.append('#2 (R103.1 - enforcement agency)')
    else:
        errors.append('#2 (R103.1) - section not found')

    # Amendment #3 & #4: R105.2 - Work exempt from permit + Ordinary Repairs subsection
    pattern = r'(### R105\.2\s*\n\n)(R105\.2 Work exempt from permit\.\s*\n\n)([EI\s]*\n)?(.*?)(\n---)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        old_content = match.group(4).strip() if match.group(4) else ""
        new_content = '''Building: 1. One-story detached accessory structures, provided that the floor area does not exceed 200 square feet provided there are no utilities. 2. Fences not over 7 feet (2134 mm) high. However, if any of the following applies an informational permit is required: Located on a corner lot and greater than 3 feet in height; and/or Located within a designated FEMA Flood Hazard Area; and/or Located within a designated wash; and/or in a platted subdivision. 5. Sidewalks, and Driveways, Concrete walkways, not in County right-of-way, and patio slabs. 6. Painting, papering, tiling, carpeting, cabinets, counter tops and similar finish work including flooring of wood, vinyl, ceramic, stone, masonry or carpeting. 10. Decks less than 30-inches in height above the lowest grade within 5-feet of deck edge. 11. Re-roofing (when no structural changes are proposed or any reinforcement is required to add heavier roofing materials), re-siding or replacement of exterior trim. 12. Replacing or adding gutters or downspouts. 13. Replacing or adding soffit, gable, or roof ventilation. 14. Replacing existing windows or doors with no structural changes. 15. Replacing existing appliances or internal light fixtures. 16. Replacing like for like or repairing existing furnace, air-conditioner, cooler, heat pump, or heater.'''

        replacement = (f'{match.group(1)}{match.group(2)}'
                      f'**[COCHISE COUNTY AMENDMENT #3]**\n\n'
                      f'<del>{sanitize_for_inline_html(old_content, 800)}</del>\n\n'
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
                      f'Section R105.2.2 Repairs of this code.{match.group(5)}')
        amended = amended[:match.start()] + replacement + amended[match.end():]
        applied.append('#3 (R105.2 - work exempt from permit)')
        applied.append('#4 (R105.2.2.1 - ordinary repairs - NEW)')
    else:
        errors.append('#3 (R105.2) - section not found')
        errors.append('#4 (R105.2.2.1) - depends on #3')

    # Amendment #5: R108.3 - Building permit valuations
    pattern = r'(### R108\.3\s*\n\n)(R108\.3 Building permit valuations\.\s*\n\n)(.*?)(\n---)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        old_content = match.group(3).strip()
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
        replacement = (f'{match.group(1)}{match.group(2)}'
                      f'**[COCHISE COUNTY AMENDMENT #5]**\n\n'
                      f'<del>{sanitize_for_inline_html(old_content)}</del>\n\n'
                      f'<ins>{new_content}</ins>{match.group(4)}')
        amended = amended[:match.start()] + replacement + amended[match.end():]
        applied.append('#5 (R108.3 - permit valuations)')
    else:
        errors.append('#5 (R108.3) - section not found')

    # Amendment #6: Table R301.2(1) - Climatic and geographic design criteria
    if 'TABLE R301.2(1)' in amended:
        pattern = r'(TABLE\s+R301\.2\(1\))'
        match = re.search(pattern, amended)
        if match:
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
    # Note: This text may not be in our extracted sections
    if '1/2-inch gypsum board' in amended or '1/2 inch gypsum board' in amended:
        amended = amended.replace('1/2-inch gypsum board',
                                 '<del>1/2-inch gypsum board</del> <ins>5/8-inch Type X gypsum board</ins> **[COCHISE COUNTY AMENDMENT #7]**')
        amended = amended.replace('1/2 inch gypsum board',
                                 '<del>1/2 inch gypsum board</del> <ins>5/8 inch Type X gypsum board</ins> **[COCHISE COUNTY AMENDMENT #7]**')
        applied.append('#7 (Table R302.6 - 5/8" Type X gypsum)')
    else:
        # Add as a note to R302.6 section
        pattern = r'(### R302\.6\s*\n\n)(.*?)(\n---)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            pos = match.end(2)
            insert_text = ('\n\n**[COCHISE COUNTY AMENDMENT #7]**\n'
                          '<ins>Table R302.6: Change 1/2-inch gypsum board to 5/8-inch Type X gypsum board</ins>')
            amended = amended[:pos] + insert_text + amended[pos:]
            applied.append('#7 (Table R302.6 - 5/8" Type X gypsum - noted)')
        else:
            errors.append('#7 (Table R302.6) - section not found')

    # Amendment #8: R302.6.1 - Insert new subsection for attic access opening
    pattern = r'(### R302\.6\s*\n\n)(.*?)(\n---)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        pos = match.end(2)
        insertion = ('\n\n**[COCHISE COUNTY AMENDMENT #8 - NEW SUBSECTION]**\n\n'
                    '<ins>**R302.6.1 Attic access opening.** The attic access opening protection supports '
                    'shall be of noncombustible material. Where a pull-down ladder is installed, it shall '
                    'be a fire-rated ladder assembly.</ins>')
        amended = amended[:pos] + insertion + amended[pos:]
        applied.append('#8 (R302.6.1 - attic access opening - NEW)')
    else:
        errors.append('#8 (R302.6.1) - insertion point not found')

    # Amendment #9: R314.6 - Smoke alarms not on dedicated circuit
    pattern = r'(### R314\.6\s*\n\n)(R314\.6 Power source\.\s*\n\n)(.*?)(\n---)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        old_content = match.group(3).strip()
        insertion = (' Smoke alarms shall not be installed on a dedicated circuit and shall originate '
                    'from a general-purpose branch circuit.')
        new_content = old_content + f'\n\n<ins>{insertion}</ins> **[COCHISE COUNTY AMENDMENT #9]**'
        replacement = f'{match.group(1)}{match.group(2)}{new_content}{match.group(4)}'
        amended = amended[:match.start()] + replacement + amended[match.end():]
        applied.append('#9 (R314.6 - smoke alarms)')
    else:
        errors.append('#9 (R314.6) - section not found')

    # Amendment #10: R606.11 - Masonry walls reinforcement
    pattern = r'(### R606\.11\s*\n\n)(R606\.11 Anchorage\.\s*\n\n)([EI\s]*\n)?(.*?)(\n---)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        old_content = match.group(4).strip() if match.group(4) else ""
        new_content = 'Masonry walls shall be reinforced and anchored.'
        replacement = (f'{match.group(1)}{match.group(2)}'
                      f'**[COCHISE COUNTY AMENDMENT #10]**\n\n'
                      f'<del>{sanitize_for_inline_html(old_content, 500)}</del>\n\n'
                      f'<ins>{new_content}</ins>{match.group(5)}')
        amended = amended[:match.start()] + replacement + amended[match.end():]
        applied.append('#10 (R606.11 - masonry reinforcement)')
    else:
        errors.append('#10 (R606.11) - section not found')

    # Amendment #11: R606.11(2) - Retitle for Seismic Design Category B
    if 'R606.11' in amended or '606.11(2)' in amended:
        pattern = r'(FIGURE R606\.11\(2\)|606\.11\(2\))'
        match = re.search(pattern, amended)
        if match:
            pos = match.end()
            insert_text = (' **[COCHISE COUNTY AMENDMENT #11]**\n'
                          '<ins>*Retitled: Requirements for Reinforced Grouted Masonry Construction in '
                          'Seismic Design Category B*\n'
                          '*Changed: #4 bars at 10 ft. o.c. to 4\' o.c.; add one 1/2" bar @ top of foundation; '
                          'add two 1/2" bars @ bottom of foundation; add one 1/2" bar @ top of wall; '
                          'add one 1/2" bar @ roof connection.*</ins>')
            amended = amended[:pos] + insert_text + amended[pos:]
            applied.append('#11 (R606.11(2) - seismic design category B)')
        else:
            # Add as note in R606.11 section
            pattern2 = r'(### R606\.11\s*\n\n)(.*?)(\n---)'
            match2 = re.search(pattern2, amended, re.DOTALL)
            if match2:
                pos = match2.end(2)
                insert_text = ('\n\n**[COCHISE COUNTY AMENDMENT #11]**\n'
                              '<ins>*Figure R606.11(2) Retitled: Requirements for Reinforced Grouted Masonry Construction in '
                              'Seismic Design Category B*\n'
                              '*Changed: #4 bars at 10 ft. o.c. to 4\' o.c.; add one 1/2" bar @ top of foundation; '
                              'add two 1/2" bars @ bottom of foundation; add one 1/2" bar @ top of wall; '
                              'add one 1/2" bar @ roof connection.*</ins>')
                amended = amended[:pos] + insert_text + amended[pos:]
                applied.append('#11 (R606.11(2) - seismic design category B - noted)')
            else:
                errors.append('#11 (606.11(2)) - section not found')
    else:
        errors.append('#11 (R606.11) - section not found')

    # Amendment #12: R606.12.2.3.3 - Change maximum spacing to 4 feet
    pattern = r'(### R606\.12\.2\.3\.3\s*\n\n)(.*?)(\n---)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        old_content = match.group(2).strip()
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
        errors.append('#12 (R606.12.2.3.3) - section not found')

    # Amendment #13: Chapter 11 - Delete entire chapter, revert to 2012 IECC
    # Add as informational note since we don't have Chapter 11 extracted
    doc_lines = amended.split('\n')
    # Find a good place to add it - after Chapter 6
    insert_pos = amended.find('## CHAPTER 36')
    if insert_pos == -1:
        insert_pos = amended.find('## END OF DOCUMENT')

    if insert_pos > 0:
        chapter_11_note = '''
## CHAPTER 11 - ENERGY EFFICIENCY

**[COCHISE COUNTY AMENDMENT #13: CHAPTER DELETED]**

<del>*Chapter 11 Energy Efficiency (entire chapter)*</del>

<ins>This chapter is deleted from the 2015 IRC and reverts to the provisions of Chapter 4 in the 2012 IECC. Where any referenced code section conflicts with this amendment, the Building Official shall have authority to make determinations, at such time, for code compliance.</ins>

---

'''
        amended = amended[:insert_pos] + chapter_11_note + amended[insert_pos:]
        applied.append('#13 (Chapter 11 - DELETED, use 2012 IECC)')
    else:
        errors.append('#13 (Chapter 11) - insertion point not found')

    # Amendment #14: E3601.6.2 - Service disconnecting means surface mounted
    pattern = r'(### E3601\.6\.2\s*\n\n)(.*?)(\n---)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        old_content = match.group(2).strip()
        insertion = ' Service disconnecting means and risers shall be surface mounted.'
        new_content = old_content + f'\n\n<ins>{insertion}</ins> **[COCHISE COUNTY AMENDMENT #14]**'
        replacement = f'{match.group(1)}{new_content}{match.group(3)}'
        amended = amended[:match.start()] + replacement + amended[match.end():]
        applied.append('#14 (E3601.6.2 - surface mounted)')
    else:
        errors.append('#14 (E3601.6.2) - section not found')

    # Amendment #15: E3602.1 - Minimum 200 amperes service
    pattern = r'(### E3602\.1\s*\n\n)(.*?)(\n---)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        old_content = match.group(2).strip()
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
        errors.append('#15 (E3602.1) - section not found')

    # Amendment #16: E3608.1 - Concrete-encased electrode for accessory structures
    pattern = r'(### E3608\.1\s*\n\n)(.*?)(\n---)'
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
        errors.append('#16 (E3608.1) - section not found')

    # Amendment #17: E3901.2.2 - Delete word "fireplaces"
    pattern = r'(### E3901\.2\.2\s*\n\n)(.*?)(\n---)'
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
        errors.append('#17 (E3901.2.2) - section not found')

    # Amendment #18: E3901.10 - Hallways/foyers receptacle spacing
    pattern = r'(### E3901\.10\s*\n\n)(.*?)(\n---)'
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
        errors.append('#18 (E3901.10) - section not found')

    # Amendment #19: E4003.12 - Doorbell transformer placement
    pattern = r'(### E4003\.12\s*\n\n)(.*?)(\n---)'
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
        errors.append('#19 (E4003.12) - section not found')

    # Amendment #20: Appendices adoption - Add to front matter
    # Find the legal notice section
    insert_pos = amended.find('---\n\n## CHAPTER 1')
    if insert_pos > 0:
        appendix_note = '''

**[COCHISE COUNTY AMENDMENT #20 - APPENDIX ADOPTION]**

The following IRC Appendices are hereby adopted:
- Appendix A: Sizing and Capacities of Gas Piping
- Appendix B: Sizing of Venting Systems
- Appendix C: Exit Terminals of Mechanical Draft and Direct-Vent Venting Systems
- Appendix D: Recommended Procedure for Safety Inspection of an Existing Appliance Installation
- Appendix G: Swimming Pools, Spas, and Hot Tubs
- Appendix H: Patio Covers
- Appendix J: Existing Buildings and Structures
- Appendix K: Sound Transmission

'''
        amended = amended[:insert_pos] + appendix_note + amended[insert_pos:]
        applied.append('#20 (Appendices A, B, C, D, G, H, J, K adopted)')
    else:
        errors.append('#20 (Appendices) - insertion point not found')

    return amended, applied, errors


def main():
    """Main execution."""
    base_dir = Path(__file__).parent.parent

    input_file = base_dir / 'src' / 'markdown' / 'Cochise_County_Building_Code_2015_IRC_Professional.md'
    output_file = base_dir / 'output' / 'Cochise_County_IRC_2015_Amended_Complete.md'

    print("=" * 70)
    print("Applying All 20 IRC Amendments (Fixed Version)")
    print("=" * 70)

    if not input_file.exists():
        print(f"\nERROR: Base IRC document not found: {input_file}")
        return

    print(f"\nLoading base document: {input_file}")
    doc_text = load_document(input_file)
    print(f"Document size: {len(doc_text):,} characters")

    print("\nApplying amendments...")
    amended_text, applied, errors = apply_amendments(doc_text)

    print(f"\nSaving amended document: {output_file}")
    save_document(output_file, amended_text)
    print(f"New document size: {len(amended_text):,} characters")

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
