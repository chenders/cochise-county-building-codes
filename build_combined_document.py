#!/usr/bin/env python3
"""Build the combined IBC + Cochise County amendments document."""

import json
import os
from datetime import datetime

def load_amendments():
    """Load parsed amendments."""
    with open('parsed_amendments.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def load_ibc_chapter(chapter_num):
    """Load an IBC chapter file."""
    chapter_file = f"ibc_chapters/chapter_{chapter_num:02d}.txt"
    if os.path.exists(chapter_file):
        with open(chapter_file, 'r', encoding='utf-8') as f:
            return f.read()
    return None

def get_ibc_amendments_for_section(amendments, section):
    """Get all IBC amendments that apply to a specific section."""
    ibc_amendments = amendments.get('IBC', {}).get('amendments', [])
    matching = []
    for amend in ibc_amendments:
        # Match section numbers (e.g., "101.1" matches "101.1")
        if amend['section'].startswith(section):
            matching.append(amend)
    return matching

def build_cover_page():
    """Build the cover page."""
    return f"""# COCHISE COUNTY, ARIZONA
# BUILDING CODE REFERENCE DOCUMENT

## 2015 International Building Code (IBC)
## with Cochise County Local Amendments

---

**Document Purpose:** This is a comprehensive reference combining the 2015 International Building Code
with Cochise County, Arizona local amendments adopted under Resolution 21-15.

**Effective Date:** August 26, 2021

**For:** Unincorporated areas of Cochise County, Arizona

**Document Created:** {datetime.now().strftime('%B %d, %Y')}

---

## IMPORTANT DISCLAIMERS

**This is an UNOFFICIAL reference document created for personal use only.**

1. **Official Authority:** In case of any discrepancy between this document and official hard copies,
   the official hard copies maintained by Cochise County Development Services shall govern.

2. **Copyright:** The base International Building Code © International Code Council. Used under fair
   use for personal reference. Local amendments are public domain as government documents.

3. **Verification:** Always verify current code adoptions before beginning any project by contacting:
   - Cochise County Development Services
   - Phone: (520) 432-9300
   - Email: developmentservices@cochise.az.gov
   - Address: 1415 Melody Lane, Building F, Bisbee, AZ 85603

4. **Updates:** Building codes are updated periodically. This document reflects codes as of August 2021.

5. **Professional Advice:** For complex projects, engage licensed professionals (architects, engineers,
   contractors) to ensure code compliance.

---

## HOW TO USE THIS DOCUMENT

This document is organized with:

- **[BASE CODE]** = Text from the 2015 International Building Code
- **[COCHISE COUNTY AMENDMENT]** = Local amendments that modify or supplement the base code

**Reading Order:**
1. Read the base code section
2. Immediately following, read any Cochise County amendments that modify that section
3. Where amendments conflict with base code, the amendment prevails

---

## TABLE OF CONTENTS

- Cover Page and Disclaimers (this section)
- Cochise County Code Summary
- 2015 IBC Chapters 1-35 with Inline Amendments
- Cross-Reference Index
- Appendices

---

"""

def build_cochise_summary(amendments):
    """Build a summary of Cochise County amendments."""
    summary = """# COCHISE COUNTY CODE SUMMARY

## Adopted Codes (Resolution 21-15)

Effective: August 26, 2021

### Building Codes:
- **2015 International Building Code (IBC)** - Commercial, industrial, multi-family
- **2015 International Residential Code (IRC)** - Single-family homes and townhouses
- **2015 International Existing Building Code (IEBC)** - Renovation and alterations

### Systems Codes:
- **2015 International Plumbing Code (IPC)** - Plumbing installations
- **2015 International Mechanical Code (IMC)** - HVAC systems
- **2014 National Electrical Code (NEC/NFPA 70)** - Electrical work
- **2015 International Fuel Gas Code (IFGC)** - Gas installations

### Safety Codes:
- **2015 International Fire Code (IFC)** - Fire protection and life safety
- **2015 International Swimming Pool and Spa Code** - Pool safety
- **2012 International Energy Conservation Code (IECC)** - Energy efficiency

### Special Provisions:
- **Appendix Q from 2018 IRC** - Tiny houses (296-400 sq ft)
- **Sound Attenuation Ordinance** - Per ARS 28-8481 and 28-8482

---

## Climatic and Geographic Design Criteria (Table R301.2(1))

**Critical design parameters for Cochise County:**

| Parameter | Value |
|-----------|-------|
| **Ground Snow Load** | Below 4600 ft: 0 lb/sf<br>4600-5000 ft: 5 lb/sf<br>Above 5000 ft: 10 lb/sf |
| **Wind Speed** | 115 mph (3-second gust) |
| **Wind Exposure** | Category C |
| **Seismic Design Category** | B |
| **Rainfall** | 3 inches per hour |
| **Frost Line Depth** | Below 5500 ft: 0 inches<br>Above 5500 ft: 12 inches |
| **Termite** | Very Heavy |
| **Weathering** | Negligible |
| **Decay** | None to Slight |

---

## Key Local Amendments Summary

### Water Conservation Requirements (IPC)
- **All urinals must be waterless** - no water-using urinals permitted
- Lavatory/kitchen faucets: **3 GPM max** at 80 psi
- Shower heads: **3 GPM max**
- Water closets: **1.6 gallons per flush max**
- Hot water on demand: **0.6 gallons max** before hot water delivery
- Pressure-reducing valves required for new single-family homes

### Electrical Requirements (IRC/NEC)
- Minimum service for one-family dwellings: **200 amperes**
- Service disconnecting means must be **surface-mounted and exterior**
- Smoke alarms **shall NOT be on dedicated circuits**
- All accessory structures with concrete foundations require **concrete-encased grounding electrode**

### Structural Requirements
- Minimum footing depth: **12 inches for 1000 psf** or **18 inches for Table 1806.2 values**
- Masonry reinforcement: **#4 bars at 4 ft o.c.** (strengthened from base code)
- Fire-resistance rated assemblies: **5/8-inch Type X gypsum** (upgraded from 1/2-inch)

### Fire Protection
- Automatic sprinklers required for buildings **more than two stories** (modified threshold)
- Fire pump and sprinkler riser rooms must have **exterior door access**
- Low-level exit signs required in **hotel corridors**

### Swimming Pools
- Residential pool definition: **over 24 inches deep**
- Barrier height: **minimum 60 inches** (increased from standard)

---

## Amendment Counts by Code

"""

    for code_key in ['IBC', 'IRC', 'IPC', 'IMC', 'NEC', 'IEBC', 'IFC', 'IECC', 'IFGC', 'ISPSC', 'TINY']:
        code_data = amendments.get(code_key, {})
        if code_data.get('amendments'):
            count = len(code_data['amendments'])
            name = code_data.get('name', code_key)
            summary += f"- **{name}**: {count} amendments\n"

    summary += "\n---\n\n"
    return summary

def main():
    """Main document building function."""
    print("Building combined document...")

    # Load data
    amendments = load_amendments()

    # Start building the document
    document = []

    # Cover page
    document.append(build_cover_page())

    # Cochise County summary
    document.append(build_cochise_summary(amendments))

    # Check how many chapters we have
    chapter_count = len([f for f in os.listdir('ibc_chapters') if f.startswith('chapter_')])
    print(f"Found {chapter_count} IBC chapters extracted")

    # Save what we have so far
    with open('combined_building_code.md', 'w', encoding='utf-8') as f:
        f.write(''.join(document))

    print(f"✓ Created preliminary document: combined_building_code.md")
    print(f"  Waiting for all {35 - chapter_count} remaining chapters to extract...")

if __name__ == "__main__":
    main()
