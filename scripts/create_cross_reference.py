#!/usr/bin/env python3
"""Create cross-reference index for the combined document."""

import json
import re

def load_amendments():
    """Load parsed amendments."""
    with open('parsed_amendments.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def create_cross_reference():
    """Create a cross-reference index."""

    amendments = load_amendments()

    index = """
# CROSS-REFERENCE INDEX

## IBC Sections Modified by Cochise County Amendments

This index shows which sections of the 2015 International Building Code are modified
by Cochise County local amendments. Sections listed below have local requirements that
supersede the base code.

---

### International Building Code (IBC) Amendments

"""

    ibc_amends = amendments.get('IBC', {}).get('amendments', [])

    # Sort by section number
    ibc_amends_sorted = sorted(ibc_amends, key=lambda x: x['section'])

    for amend in ibc_amends_sorted:
        section = amend['section']
        num = amend['number']
        # Get first line of amendment text
        first_line = amend['text'].split('\n')[0][:100]
        index += f"- **Section {section}** (Amendment #{num}): {first_line}...\n"

    index += "\n---\n\n"

    # Add other code amendments summary
    for code_key in ['IRC', 'IPC', 'IMC', 'NEC', 'IEBC', 'IFC', 'IECC', 'IFGC', 'ISPSC']:
        code_data = amendments.get(code_key, {})
        amends_list = code_data.get('amendments', [])

        if amends_list:
            code_name = code_data.get('name', code_key)
            index += f"### {code_name} Amendments\n\n"
            index += f"**Total amendments:** {len(amends_list)}\n\n"

            index += "**Sections modified:**\n"
            for amend in amends_list[:20]:  # Show first 20
                section = amend.get('section', 'Unknown')
                num = amend.get('number', '?')
                index += f"- Section {section} (Amendment #{num})\n"

            if len(amends_list) > 20:
                index += f"- ... and {len(amends_list) - 20} more\n"

            index += "\n---\n\n"

    # Add quick reference guide
    index += """
## Quick Reference: Most Common Amendments

### Water Conservation (applies to ALL construction)
- Waterless urinals required (IPC)
- 3.0 GPM maximum for faucets and showers (IPC)
- 1.6 gallons per flush for toilets (IPC)
- Hot water on demand with 0.6 gallon maximum delivery (IPC)
- Pressure-reducing valves for new homes (IPC)

### Electrical (residential)
- 200-ampere minimum service (IRC Section E3602.1)
- Exterior service disconnecting means (IRC Section E3601.6.2)
- Smoke alarms NOT on dedicated circuits (IRC Section R314.6)
- Concrete-encased grounding for accessory structures (IRC Section E3608.1)

### Structural
- Footing depth: 12" (1000 PSF) or 18" (Table values) (IBC Sections 1807.1, 1809.1)
- Enhanced masonry reinforcement (IRC Section R606.11)
- 5/8" Type X gypsum for fire-rated assemblies (IBC/IRC various)

### Fire Protection
- Sprinklers for buildings > 2 stories (IBC Section 903.2.11.3)
- Exterior access for fire pump rooms (IFC Section 901.4.6)

### Swimming Pools
- 24" depth threshold for pool regulations (ISPSC Section 202)
- 60" minimum barrier height (ISPSC Section 305.2.1)

---

## How to Find Information

1. **For IBC base code:** Scroll to the relevant chapter (Chapters 1-35)
2. **For local amendments:** Check the comprehensive amendments section at end of document
3. **For specific topics:** Use your PDF reader's search function (Ctrl+F or Cmd+F)
4. **For cross-references:** Use this index to find which sections have local modifications

---

## Contact Information for Questions

**Cochise County Development Services - Building Safety Division**

- **Address:** 1415 Melody Lane, Building F, Bisbee, AZ 85603
- **Phone:** (520) 432-9300
- **Fax:** (520) 432-9278
- **Email:** developmentservices@cochise.az.gov
- **Website:** www.cochise.az.gov/211/Building-Safety

**Building Official:** Paul Esparza
- **Email:** pesparza@cochise.az.gov
- **Phone:** (520) 432-9300

**Office Hours:** Monday-Friday, 8:00 AM - 5:00 PM

---
"""

    return index

def main():
    """Generate cross-reference index."""
    print("Creating cross-reference index...")

    index = create_cross_reference()

    # Append to main document
    with open('Cochise_County_Building_Code_2015_IBC.md', 'a', encoding='utf-8') as f:
        f.write("\n\n")
        f.write("="*80 + "\n")
        f.write(index)

    # Also create standalone index
    with open('Cross_Reference_Index.md', 'w', encoding='utf-8') as f:
        f.write(index)

    print("✓ Cross-reference index created")
    print("  - Appended to main document")
    print("  - Saved as standalone: Cross_Reference_Index.md")

if __name__ == "__main__":
    main()
