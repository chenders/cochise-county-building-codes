---
layout: default
title: Home
nav_order: 1
description: "Cochise County Building Codes - Unofficial reference documentation for 2015 International Building Code series with local amendments"
permalink: /
---

# Cochise County Building Codes
{: .fs-9 }

Unofficial Reference Documentation
{: .fs-6 .fw-300 }

Automated extraction and processing of 2015 International Building Code series with Cochise County, Arizona local amendments. Professional PDF and HTML documentation with visual amendment markers.
{: .fs-5 .fw-300 }

[Download Latest Release](https://github.com/chenders/cochise-county-building-codes/releases/latest){: .btn .btn-primary .fs-5 .mb-4 .mb-md-0 .mr-2 }
[View on GitHub](https://github.com/chenders/cochise-county-building-codes){: .btn .fs-5 .mb-4 .mb-md-0 }

---

{: .warning }
> **IMPORTANT - This is an UNOFFICIAL reference.**
>
> Always verify with [Cochise County Development Services](https://www.cochise.az.gov/planning-building-development):
> - **Address:** 1415 Melody Lane, Building F, Bisbee, AZ 85603
> - **Phone:** (520) 432-9300
> - **Email:** developmentservices@cochise.az.gov

---

## Features

✅ **Complete Code Coverage** - Full extraction of IBC and IRC with all chapters and sections

✅ **Professional PDFs** - Print-ready documents with headers, footers, and table of contents

✅ **100% Amendment Application** - All Cochise County amendments successfully applied (Resolution 21-15)

✅ **Visual Amendment Markers** - Red strikethrough deletions, green highlighted insertions

✅ **Cross-Reference Links** - Clickable section references throughout documents

✅ **Docker Support** - Reproducible builds without local setup

---

## Available Downloads

### Current Release: v0.1.1-beta

| Document | Description | Format | Size |
|:---------|:------------|:-------|:-----|
| **IBC 2015 with Amendments** | International Building Code with 21 local amendments | PDF | 2.9 MB |
| **IRC 2015 with Amendments** | International Residential Code with 20 local amendments | PDF | 2.3 MB |

[📥 Download All Files from Latest Release](https://github.com/chenders/cochise-county-building-codes/releases/latest){: .btn .btn-blue }

Each document includes:
- Full base code text from ICC Digital Codes
- All Cochise County local amendments inline
- Table of contents with clickable navigation
- Professional headers/footers with page numbers
- Visual amendment markers (strikethrough deletions, highlighted insertions)

---

## What's Included

This project documents the **2015 International Building Code series** adopted by Cochise County under **Resolution 21-15**, including:

### Completed

- ✅ **IBC** - International Building Code 2015 with 21 local amendments
- ✅ **IRC** - International Residential Code 2015 with 20 local amendments
- ✅ Professional PDF generation with complete styling
- ✅ 118 automated tests passing

### Planned (Adopted Codes)

- ⏳ **IPC** - International Plumbing Code (water conservation requirements)
- ⏳ **IMC** - International Mechanical Code (HVAC system requirements)
- ⏳ **IFC** - International Fire Code (fire pump rooms, fire lanes)
- ⏳ **IFGC** - International Fuel Gas Code
- ⏳ **IEBC** - International Existing Building Code (renovations/alterations)
- ⏳ **NEC** - National Electrical Code 2014
- ⏳ **IECC** - International Energy Conservation Code 2012
- ⏳ **ISPSC** - International Swimming Pool and Spa Code

---

## Amendment Example

Amendments are clearly marked in the documents:

```markdown
[COCHISE COUNTY AMENDMENT #12]

R311.7.8.2 Treads. The minimum tread depth shall be 10 inches 11 inches.
```

In the PDF, deletions appear in red with strikethrough and insertions in green with underline.

---

## For Developers

This project uses automated extraction, amendment application, and professional document generation:

### Quick Start

```bash
# Install dependencies
poetry install
poetry run playwright install chromium

# Generate professional PDFs
poetry run python scripts/generate_professional_pdf.py IBC
poetry run python scripts/generate_professional_pdf.py IRC

# Run tests
poetry run pytest tests/ -v
```

### Documentation

- [Architecture](/docs/ARCHITECTURE.html) - Project structure and data flow
- [Building](/docs/BUILDING.html) - Detailed build instructions
- [Contributing](/docs/CONTRIBUTING.html) - How to contribute
- [Data Quality](/docs/DATA_QUALITY.html) - Validation report (97.6% match rate)

### Requirements

- Python 3.10+
- [Poetry](https://python-poetry.org/docs/#installation) (dependency management)
- Pandoc (document conversion)
- WeasyPrint (PDF generation)

---

## Legal Notice

**Base Codes:** © International Code Council (ICC) - Fair use for reference purposes

**Local Amendments:** Public domain

**Applicability:** Unincorporated Cochise County areas only. Incorporated cities and towns within Cochise County (Bisbee, Sierra Vista, Douglas, Tombstone, Willcox, Benson) adopt their own separate codes.

**Resolution:** Codes adopted under Cochise County Resolution 21-15

**Verification Required:** This is an unofficial reference. Always verify code requirements with Cochise County Development Services before proceeding with design or construction.

---

## Contact

**For Official Code Information:**
- Cochise County Development Services
- 1415 Melody Lane, Building F, Bisbee, AZ 85603
- Phone: (520) 432-9300
- Email: developmentservices@cochise.az.gov
- Website: [cochise.az.gov/planning-building-development](https://www.cochise.az.gov/planning-building-development)

**For Project Issues or Contributions:**
- [GitHub Issues](https://github.com/chenders/cochise-county-building-codes/issues)
- [Contributing Guide](https://github.com/chenders/cochise-county-building-codes/blob/main/docs/CONTRIBUTING.md)

---

<small>
Last updated: {{ site.time | date: "%B %d, %Y" }}
</small>
