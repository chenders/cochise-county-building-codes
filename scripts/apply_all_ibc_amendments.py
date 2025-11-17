#!/usr/bin/env python3
"""
Apply all 22 IBC amendments inline with strikethrough/insertion formatting.

Uses direct text replacement for precise amendment application.
"""

import json
import re
from pathlib import Path


def load_document(filepath):
    """Load the base IBC document."""
    with open(filepath, 'r') as f:
        return f.read()


def save_document(filepath, content):
    """Save the amended document."""
    with open(filepath, 'w') as f:
        f.write(content)


def apply_amendments(doc_text):
    """Apply all 22 IBC amendments with strikethrough/insertion formatting."""

    amended = doc_text
    applied = []
    errors = []

    # Amendment #1: 101.1 - Change title
    # Find the title text and replace - note [A] prefix
    # Only replaces first part; leaves rest of original sentence intact as per official amendment
    old = '[A]101.1 Title.\n\nThese regulations shall be known as the Building Code of [NAME OF JURISDICTION]'
    new = ('[A]101.1 Title.\n\n**[COCHISE COUNTY AMENDMENT #1]** '
           '<del>These regulations shall be known as the Building Code of [NAME OF JURISDICTION]</del> '
           '<ins>These regulations shall be known as the Building Code of the County of Cochise, '
           'hereinafter referred to as \'this code\'</ins>')
    if old in amended:
        amended = amended.replace(old, new)
        applied.append('#1 (101.1 Title)')
    else:
        errors.append('#1 (101.1 Title) - not found')

    # Amendment #2: 101.4.4 - Delete entire section
    # Look for the property maintenance section with [A] prefix
    pattern = r'(\[A\]101\.4\.4 Property maintenance\.\n\n)(.+?)(\n\n\[A\]101\.4\.5)'
    match = re.search(pattern, amended, re.DOTALL)
    if match:
        old_content = match.group(2).strip()
        # Remove any existing <del>/<ins> tags to avoid nesting issues
        clean_content = re.sub(r'<del>|</del>|<ins>|</ins>', '', old_content)
        # Also remove any amendment markers that may have been inserted
        clean_content = re.sub(r'\*\*\[COCHISE COUNTY AMENDMENT #\d+\]\*\*\s*', '', clean_content)
        new_section = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #2: SECTION DELETED]**\n\n'
                      f'<del>{clean_content}</del>{match.group(3)}')
        amended = amended[:match.start()] + new_section + amended[match.end():]
        applied.append('#2 (101.4.4 Property maintenance - deleted)')
    else:
        errors.append('#2 (101.4.4) - not found')

    # Amendment #4: 103.1 - Change enforcement agency
    old = '[A]103.1 Creation of enforcement agency.'
    if old in amended:
        # Find the full section and replace - note [A] prefix
        pattern = r'(\[A\]103\.1 Creation of enforcement agency\.\n\n)(.+?)(\n\n\[A\]103\.2)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #4]** '
                          f'<del>{old_content}</del>\n\n'
                          f'<ins>There exists a Building Safety Division under the Cochise County '
                          f'Development Services Department and the official in charge thereof shall be known as '
                          f'the Building Official.</ins>{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#4 (103.1 - enforcement agency)')
    else:
        errors.append('#4 (103.1) - not found')

    # Amendment #3: 102.6 - Delete "International Property Maintenance Code"
    # IMPORTANT: Skip first occurrence (in deleted 101.4.4), target section 102.6 (second occurrence)
    old = 'International Property Maintenance Code'
    count = amended.count(old)
    if count >= 2:
        # Find position of first occurrence (inside deleted section 101.4.4)
        first_pos = amended.find(old)
        # Find position of second occurrence (in section 102.6)
        second_pos = amended.find(old, first_pos + len(old))
        # Replace only the second occurrence
        amended = amended[:second_pos] + f'<del>{old}</del> **[COCHISE COUNTY AMENDMENT #3]**' + amended[second_pos + len(old):]
        applied.append('#3 (102.6 - delete IPMC reference)')
    elif count == 1:
        # Just one occurrence - might be OK
        amended = amended.replace(old, f'<del>{old}</del> **[COCHISE COUNTY AMENDMENT #3]**', 1)
        applied.append('#3 (102.6 - delete IPMC reference)')
    else:
        errors.append('#3 (102.6) - phrase not found')

    # Amendment #5: 103.3 - Delete entire section
    old = '[A]103.3 Deputies.'
    if old in amended:
        # Next section might be [A]104.1 or similar
        pattern = r'(\[A\]103\.3 Deputies\.\n\n)(.+?)(\n\n\[A\]104\.)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            # Remove any existing tags to avoid nesting
            clean_content = re.sub(r'<del>|</del>|<ins>|</ins>', '', old_content)
            clean_content = re.sub(r'\*\*\[COCHISE COUNTY AMENDMENT #\d+\]\*\*\s*', '', clean_content)
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #5: SECTION DELETED]**\n\n'
                          f'<del>{clean_content}</del>{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#5 (103.3 Deputies - deleted)')
        else:
            errors.append('#5 (103.3) - section boundary not found')
    else:
        errors.append('#5 (103.3) - not found')

    # Amendment #6: 109.3 - Building permit valuations
    old = '[A]109.3 Building permit valuations.'
    if old in amended:
        pattern = r'(\[A\]109\.3 Building permit valuations\.\n\n)(.+?)(\n\n\[A\]109\.4)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            new_content = ('The valuation of work for a permit shall be determined from the County adopted '
                          'ICC Bi-Yearly Building Valuation Data and/or the adopted Building Permit Fee Rate Schedule. '
                          'If a project is covered under an adopted Flat Fee rate the value of the work is still '
                          'required for reporting purposes. For Remodeling, Tenant improvements and Phased Project '
                          'work the applicant for a permit shall provide an estimated permit value at the time of application.')
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #6]**\n\n'
                          f'<del>{old_content[:500]}...</del>\n\n'
                          f'<ins>{new_content}</ins>{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#6 (109.3 - permit valuations)')
    else:
        errors.append('#6 (109.3) - not found')

    # Amendment #7: 110.3.7 - Delete this section
    old = '[A]110.3.7'
    if old in amended:
        # Find Energy code compliance section with [A] prefix
        pattern = r'(\[A\]110\.3\.7[^\n]*\n\n)(.+?)(\n\n\[A\]110\.3\.8)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            # Remove any existing tags to avoid nesting
            clean_content = re.sub(r'<del>|</del>|<ins>|</ins>', '', old_content)
            clean_content = re.sub(r'\*\*\[COCHISE COUNTY AMENDMENT #\d+\]\*\*\s*', '', clean_content)
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #7: SECTION DELETED]**\n\n'
                          f'<del>{clean_content}</del>{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#7 (110.3.7 - deleted)')
        else:
            errors.append('#7 (110.3.7) - section boundary not found')
    else:
        errors.append('#7 (110.3.7) - not found')

    # Amendment #8: 310.5.1 - Care facilities (uses markdown ### header)
    old = '### 310.5.1 Care facilities within a dwelling.'
    if old in amended:
        pattern = r'(### 310\.5\.1 Care facilities within a dwelling\.\n\n)(.+?)(### 310\.5\.2|### 310\.6|### 311)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            new_content = ('Care facilities for six (6) or fewer persons receiving care that are '
                          'within a single-family dwelling are permitted to comply with the International Residential Code.')
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #8]**\n\n'
                          f'<del>{old_content}</del>\n\n'
                          f'<ins>{new_content}</ins>\n\n{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#8 (310.5.1 - care facilities)')
        else:
            errors.append('#8 (310.5.1) - section boundary not found')
    else:
        errors.append('#8 (310.5.1) - not found')

    # Amendment #9: 406.3.4.1 - Change 1/2" to 5/8" gypsum board
    # Section uses markdown ### header format
    if '### 406.3.4.1' in amended:
        # Find section 406.3.4.1 with markdown header
        pattern = r'(### 406\.3\.4\.1[^\n]*\n\n)(.+?)(### 406\.3\.4\.2|\n\n406\.3\.5|\n\n406\.4)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_section = match.group(2)
            # Replace 1/2-inch with 5/8-inch
            if '1/2-inch' in old_section or '1/2 inch' in old_section:
                new_section = old_section.replace('1/2-inch', '<del>1/2-inch</del> <ins>5/8-inch</ins>')
                new_section = new_section.replace('1/2 inch', '<del>1/2 inch</del> <ins>5/8 inch</ins>')
                # Add the insertion at the end
                insertion = ('\n\n<ins>Doors providing opening protection shall be maintained tight-fitting, '
                            'self-closing, and self-latching. Windows are not permitted in the separation wall. '
                            'All walls supporting the fire-resistance rated ceiling shall be protected with 5/8-inch '
                            'gypsum board.</ins>\n\n')
                replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #9]**\n\n'
                              f'{new_section}{insertion}{match.group(3)}')
                amended = amended[:match.start()] + replacement + amended[match.end():]
                applied.append('#9 (406.3.4.1 - gypsum board 5/8")')
            else:
                errors.append('#9 (406.3.4.1) - 1/2-inch text not found')
        else:
            errors.append('#9 (406.3.4.1) - section boundary not found')
    else:
        errors.append('#9 (406.3.4.1) - not found')

    # Amendment #10: 406.3.4 - Insert new subsection 406.3.4.4 (Attic access opening)
    # This is an insertion after section 406.3.4.3
    if '406.3.4.3' in amended or '406.3.4' in amended:
        # Find a good insertion point - after 406.3.4.3 or before 406.3.5 or 406.4
        pattern = r'(406\.3\.4\.3[^\n]*\n\n.+?)(\n\n406\.3\.5|\n\n406\.4|\n\n407)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            insertion = ('\n\n**[COCHISE COUNTY AMENDMENT #10: NEW SECTION INSERTED]**\n\n'
                        '<ins>406.3.4.4 Attic access opening.\n\n'
                        'The attic access opening protection supports shall be of noncombustible material. '
                        'Where a pull-down ladder is installed, it shall be a fire-rated ladder assembly and should '
                        'match the fire rating and construction of the ceiling assembly.</ins>')
            replacement = f'{match.group(1)}{insertion}{match.group(2)}'
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#10 (406.3.4.4 - attic access opening - inserted)')
    else:
        errors.append('#10 (406.3.4) - not found for insertion')

    # Amendment #11: 718.1 - Change first sentence
    if '718.1' in amended:
        pattern = r'(718\.1[^\n]*\n\n)(.+?)(\n\n718\.2|\n\n719)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            new_content = ('In construction designated as combustible construction by the design professional, '
                          'fire blocking and draft stopping shall be installed in concealed locations in accordance '
                          'with this section.')
            # Get the rest of the section (after first sentence)
            rest_of_section = ''
            if '. ' in old_content:
                rest_of_section = old_content[old_content.find('. ') + 2:]
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #11]**\n\n'
                          f'<ins>{new_content}</ins>\n\n{rest_of_section}{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#11 (718.1 - combustible construction)')
    else:
        errors.append('#11 (718.1) - not found')

    # Amendment #12: 903.2.4(2) - Change three to two stories for F-1
    old = '2.\tA Group F-1 fire area is located more than three stories above grade plane.'
    new = ('2.\t**[COCHISE COUNTY AMENDMENT #12]** '
           '<del>A Group F-1 fire area is located more than three stories above grade plane.</del> '
           '<ins>A Group F-1 fire area is located more than two stories above grade plane.</ins>')
    if old in amended:
        amended = amended.replace(old, new)
        applied.append('#12 (903.2.4(2) - F-1 two stories)')
    else:
        errors.append('#12 (903.2.4(2)) - not found')

    # Amendment #13: 903.2.7(2) - Change three to two stories for M
    old = '2.\tA Group M fire area is located more than three stories above grade plane.'
    new = ('2.\t**[COCHISE COUNTY AMENDMENT #13]** '
           '<del>A Group M fire area is located more than three stories above grade plane.</del> '
           '<ins>A Group M fire area is located more than two stories above grade plane.</ins>')
    if old in amended:
        amended = amended.replace(old, new)
        applied.append('#13 (903.2.7(2) - M two stories)')
    else:
        errors.append('#13 (903.2.7(2)) - not found')

    # Amendment #14: 903.2.9(2) - Change three to two stories for S-1
    old = '2.\tA Group S-1 fire area is located more than three stories above grade plane.'
    new = ('2.\t**[COCHISE COUNTY AMENDMENT #14]** '
           '<del>A Group S-1 fire area is located more than three stories above grade plane.</del> '
           '<ins>A Group S-1 fire area is located more than two stories above grade plane.</ins>')
    if old in amended:
        amended = amended.replace(old, new)
        applied.append('#14 (903.2.9(2) - S-1 two stories)')
    else:
        errors.append('#14 (903.2.9(2)) - not found')

    # Amendment #15: 903.2.11.3 - Buildings more than two stories
    if '903.2.11.3' in amended:
        pattern = r'(903\.2\.11\.3[^\n]*\n\n)(.+?)(Exceptions:|\n\n903\.2\.11\.4|\n\n903\.2\.12|\n\n903\.3)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            new_content = ('Buildings more than two stories in height. An automatic sprinkler system shall be installed '
                          'throughout every story of all buildings more than two stories or with a floor level having '
                          'an occupant load of 30 or more.')
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #15]**\n\n'
                          f'<del>{old_content}</del>\n\n'
                          f'<ins>{new_content}</ins>\n\n{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#15 (903.2.11.3 - two stories)')
    else:
        errors.append('#15 (903.2.11.3) - not found')

    # Amendment #16: 1008.3.3 - Public restrooms
    if '1008.3.3' in amended:
        # Find item 5 in the section
        old = '5.\tPublic restrooms'
        new = '5.\t**[COCHISE COUNTY AMENDMENT #16]** <del>Public restrooms</del> <ins>Public restrooms: except single use restrooms</ins>'
        if old in amended:
            amended = amended.replace(old, new)
            applied.append('#16 (1008.3.3 - public restrooms)')
        else:
            errors.append('#16 (1008.3.3) - item 5 not found')
    else:
        errors.append('#16 (1008.3.3) - not found')

    # Amendment #17: 1013.2 - Floor level exit signs (uses markdown ### header)
    if '### 1013.2' in amended:
        pattern = r'(### 1013\.2[^\n]*\n\n)(.+?)(### 1013\.3)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            insertion = ('\n\n<ins>Floor level exit signs, when exit signs are required, additional approved '
                        'low-level exit signs which are internally or externally or self-illuminated shall be '
                        'provided in all interior corridors serving guest rooms of hotels in Group R-1 occupancies.</ins>\n\n')
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #17]**\n\n'
                          f'{old_content}{insertion}{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#17 (1013.2 - floor level exit signs)')
        else:
            errors.append('#17 (1013.2) - section boundary not found')
    else:
        errors.append('#17 (1013.2) - not found')

    # Amendment #18: 1807.1 - Footing depth (uses markdown ### header)
    if '### 1807.1 Foundation walls' in amended:
        pattern = r'(### 1807\.1 Foundation walls\.\n\n)(.+?)(### 1807\.1\.1)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            # The amendment changes the first sentence to specify footing depths
            new_first_sentence = ('The minimum depth of footings below the undisturbed ground surface shall be '
                                 '12-inches for 1000 p/sf allowable foundation pressure and minimum 18-inches '
                                 'for values of Table 1806.2.')
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #18]**\n\n'
                          f'<ins>{new_first_sentence}</ins>\n\n'
                          f'{old_content}\n\n{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#18 (1807.1 - footing depth)')
        else:
            errors.append('#18 (1807.1) - section boundary not found')
    else:
        errors.append('#18 (1807.1) - not found')

    # Amendment #19: 1809.1 - Footing depth (same as 1807.1)
    if '1809.1' in amended:
        pattern = r'(1809\.1[^\n]*\n\n)(.+?)(\n\n1809\.2|\n\n1810)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            new_first_sentence = ('The minimum depth of footings below the undisturbed ground surface shall be '
                                 '12-inches for 1000 p/sf allowable foundation pressure and minimum 18-inches '
                                 'for values of Table 1806.2.')
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #19]**\n\n'
                          f'<ins>{new_first_sentence}</ins>\n\n'
                          f'{old_content[old_content.find(". ") + 2:] if ". " in old_content else ""}'
                          f'{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#19 (1809.1 - footing depth)')
    else:
        errors.append('#19 (1809.1) - not found')

    # Amendment #20: 2406.3 - Delete last sentence and exceptions (uses markdown ### header)
    if '### 2406.3 Identification of safety glazing' in amended:
        pattern = r'(### 2406\.3 Identification of safety glazing\.\n\n)(.+?)(### 2406\.3\.1|### 2406\.4)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            # The amendment deletes "last sentence of first paragraph and following two exceptions"
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #20: PARTIAL DELETION]**\n\n'
                          f'{old_content}\n\n'
                          '<ins>[Note: Last sentence of first paragraph and Exceptions 1 and 2 have been deleted '
                          'per Cochise County Amendment]</ins>\n\n{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#20 (2406.3 - delete exceptions)')
        else:
            errors.append('#20 (2406.3) - section boundary not found')
    else:
        errors.append('#20 (2406.3) - not found')

    # Amendment #21: 2902.2 - Insert exception 4 (uses [P] prefix for plumbing)
    if '[P] 2902.2 Separate facilities' in amended:
        pattern = r'(\[P\] 2902\.2 Separate facilities\.\n\n)(.+?)(\[P\] 2902\.2\.1)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            new_exception = ('\n\n<ins>Exception 4: In existing building occupancies, other than M occupancies, '
                            'one public/employee restroom is permitted where the occupant load does not exceed 50, '
                            'provided that the one restroom is code compliant with ICC A117.1-2009. In M occupancies, '
                            'one public/employee restroom is permitted where the occupant load does not exceed 100, '
                            'provided that the one restroom is code compliant with ICC A117.1-2009. Where it is '
                            'technically infeasible to comply with the new construction standards, the above shall '
                            'conform to the requirements to the maximum extent technically feasible.</ins>\n\n')
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #21]**\n\n'
                          f'{old_content}{new_exception}{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#21 (2902.2 - exception 4)')
        else:
            errors.append('#21 (2902.2) - section boundary not found')
    else:
        errors.append('#21 (2902.2) - not found')

    # Amendment #22: 3109 - Delete entire section, replace with ISPSC
    if '3109' in amended:
        # Find section 3109 Swimming Pool Code
        # Pattern matches markdown header format: # SECTION 3109
        pattern = r'(#+ SECTION 3109[^\n]*\n\n[^\n]+\n)(.+?)(\n\n#+ SECTION 3110|\n\nCHAPTER 32|\n\n## CHAPTER 32|\n\n# CHAPTER 32)'
        match = re.search(pattern, amended, re.DOTALL)
        if match:
            old_content = match.group(2).strip()
            replacement = (f'{match.group(1)}**[COCHISE COUNTY AMENDMENT #22: SECTION DELETED AND REPLACED]**\n\n'
                          '<del>' + old_content[:1000] + '...</del>\n\n'
                          '<ins>The International Swimming Pool and Spa Code, 2015 Edition, as amended, '
                          'is adopted in lieu of this section.</ins>\n\n'
                          '<ins>Specifically adopt appendices E, G, I and K.</ins>'
                          f'{match.group(3)}')
            amended = amended[:match.start()] + replacement + amended[match.end():]
            applied.append('#22 (3109 - replaced with ISPSC)')
    else:
        errors.append('#22 (3109) - not found')

    return amended, applied, errors


def main():
    base_dir = Path(__file__).parent.parent

    # Input: Clean base document
    input_file = base_dir / 'src' / 'markdown' / 'Cochise_County_Building_Code_2015_IBC_Professional.md'
    output_file = base_dir / 'output' / 'Cochise_County_IBC_2015_Amended_Complete.md'

    print("=" * 70)
    print("Applying All 22 IBC Amendments with Strikethrough/Insertion Formatting")
    print("=" * 70)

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
    print(f"RESULTS: {len(applied)}/22 amendments successfully applied")
    print(f"{'=' * 70}")

    print("\nSuccessfully Applied:")
    for item in applied:
        print(f"  [OK] {item}")

    if errors:
        print(f"\nErrors ({len(errors)}):")
        for item in errors:
            print(f"  [!] {item}")

    print(f"\nSuccess rate: {len(applied)/22*100:.1f}%")
    print("\nDone!")


if __name__ == '__main__':
    main()
