# Cochise County Building Code Reference

Comprehensive building code documentation combining the 2015 International Code Series with Cochise County, Arizona local amendments (Resolution 21-15). Includes all 11 adopted codes with 124 local amendments.

[![License](https://img.shields.io/badge/License-Fair%20Use-blue.svg)](LICENSE)
[![Codes](https://img.shields.io/badge/Codes-11%20Total-green.svg)](https://codes.iccsafe.org/)
[![Amendments](https://img.shields.io/badge/Amendments-124-orange.svg)](output/combined_codes/)

## Quick Start

### View Combined Code Documents (Start Here)

Open `output/combined_codes/` to find reference documents for all 11 codes:

```bash
open output/combined_codes/EXECUTIVE_SUMMARY_Key_Amendments.md
```

**Key Files:**
- **EXECUTIVE_SUMMARY_Key_Amendments.md** - Critical requirements at a glance
- **COMPLETE_REFERENCE_BUNDLE.md** - All-in-one master document (11KB)
- **CROSS_REFERENCE_Related_Amendments.md** - Related requirements across codes
- **KEYWORD_INDEX_Searchable.md** - A-Z lookup for 124 amendments
- **Cochise_County_Building_Codes_Index.md** - Master index of all codes
- **Cochise_County_[CODE]_[YEAR].md** - Individual code documents with base text + amendments

**Generate HTML versions:**
```bash
cd output/combined_codes
for f in *.md; do pandoc "$f" -o "${f%.md}.html" --standalone --toc; done
```

**Create distribution ZIP (164KB):**
```bash
cd output
zip -r Cochise_County_Building_Codes.zip combined_codes/*.html combined_codes/*.md
```

### Codes Covered

| Code | Version | Amendments | Key Focus |
|------|---------|------------|-----------|
| IBC | 2015 | 22 | Commercial/multi-family buildings |
| IRC | 2015 | 18 | Residential construction |
| NEC | 2014 | 18 | Electrical requirements |
| IPC | 2015 | 12 | Plumbing & water conservation |
| ISPSC | 2015 | 11 | Swimming pools & spas |
| IEBC | 2015 | 9 | Existing building renovations |
| IMC | 2015 | 8 | Mechanical systems |
| IFC | 2015 | 8 | Fire protection |
| IECC | 2012 | 8 | Energy efficiency |
| IFGC | 2015 | 7 | Fuel gas systems |
| TINY | 2018 | 3 | Tiny houses (400 sq ft or less) |

### Professional PDF Generation (Docker)

Build PDFs with a single command - no local dependencies needed:

```bash
make docker
```

This will:
- Build a containerized environment with all tools (pandoc, weasyprint)
- Generate professional PDFs from the source markdown
- Save outputs to `output/` directory
- Requires only Docker - nothing else to install!

**First time?** Install Docker:
- **macOS**: `brew install --cask docker` or [docker.com](https://www.docker.com/products/docker-desktop)
- **Linux**: `sudo apt-get install docker.io`
- **Windows**: Download from [docker.com](https://www.docker.com/products/docker-desktop)

**Other Docker options:**
```bash
make docker-check  # Verify Docker is installed
make docker-full   # Build all formats (includes XeLaTeX, ~1.5GB image)
make docker-html   # Generate HTML version only
```

### Alternative: Local Build

If you prefer to install tools locally:

```bash
make  # Auto-detects installed tools and builds PDFs
```

Requires: `pandoc` and `weasyprint`. The Makefile will guide you through installation if anything is missing.

**Advanced users:** See [docs/BUILDING.md](docs/BUILDING.md) for manual pandoc commands, XeLaTeX setup, and full build process.

## What You Get

**Main Document** (`output/` directory):
- `Cochise_County_Building_Code_2015_IBC_Professional_weasyprint.pdf` (3.0MB)
  - All 35 IBC chapters + Cochise County amendments
  - Professional formatting with headers, footers, TOC
  - Visual distinction for local amendments (shaded boxes)
- `Cochise_County_Building_Code_2015_IBC_Professional.html` (2.7MB)
  - Web-viewable version with CSS styling

**Quick Reference Guide**:
- `Quick_Reference_Guide_weasyprint.pdf` (531KB)
  - Contractor-friendly summary of critical requirements
  - Climatic design criteria, permit checklist, key amendments

**Optional XeLaTeX** (advanced typography):
- Add `_xelatex.pdf` versions with `make docker-full` or `make xelatex`

## Features

- **Professional Typography**: Times New Roman 12pt, ICC publication standards
- **Visual Amendment Markers**: Shaded boxes clearly identify Cochise County modifications
- **Print-Ready**: Headers, footers, page numbers, multi-level table of contents
- **Multiple Formats**: PDF (WeasyPrint/XeLaTeX) and HTML

## Data Quality

**Validation Score: 97.6%** (121/124 amendments matched to base code)

| Code | Amendments | Match Rate | Base Code Status |
|------|------------|------------|------------------|
| IBC | 22 | 100% | 22 sections extracted |
| IRC | 18 | 94.4% | 15 sections extracted |
| NEC | 18 | 94.4% | NFPA auth required |
| IPC | 12 | 100% | 47 sections extracted |
| ISPSC | 11 | 100% | 10 sections extracted |
| IEBC | 9 | 100% | 9 sections extracted |
| IMC | 8 | 100% | 8 sections extracted |
| IFC | 8 | 100% | 8 sections extracted |
| IECC | 8 | 100% | 8 sections extracted |
| IFGC | 7 | 100% | 7 sections extracted |
| TINY | 3 | 66.7% | 4 sections extracted |

**Outstanding Issues (3):**
- NEC: Base code requires NFPA authentication (amendment text only)
- IRC: Chapter 11 reference (not a specific section)
- TINY: "About this appendix" (not a standard section number)

Run `python3 scripts/validate_amendments.py` for full validation report.

## Project Structure

```
building-codes/
├── README.md                   # This file
├── Makefile                    # Build automation
├── Dockerfile                  # Docker containerization
│
├── output/combined_codes/      # Combined code reference documents
│   ├── EXECUTIVE_SUMMARY_Key_Amendments.md  # Critical requirements
│   ├── COMPLETE_REFERENCE_BUNDLE.md    # All-in-one master document
│   ├── CROSS_REFERENCE_Related_Amendments.md  # Cross-code references
│   ├── KEYWORD_INDEX_Searchable.md     # A-Z searchable index
│   ├── Cochise_County_Building_Codes_Index.md
│   └── Cochise_County_[CODE]_[YEAR].md (11 files)
│
├── data/                       # Extracted code sections (JSON)
│   ├── parsed_amendments.json  # All 124 county amendments
│   ├── validation_report.json  # Data quality metrics
│   ├── ibc_sections.json       # 2015 IBC base code (~26KB)
│   ├── irc_sections.json       # 2015 IRC base code (~26KB)
│   ├── ipc_sections.json       # 2015 IPC base code (~18KB)
│   └── ... (10 more code files)
│
├── scripts/                    # Extraction and generation tools
│   ├── parse_amendments.py     # Parse county amendment PDFs
│   ├── extract_*_sections.py   # Extract base code from ICC
│   ├── generate_combined_documents.py  # Combine base + amendments
│   └── validate_amendments.py  # Cross-check amendments vs base codes
│
├── docs/                       # Additional documentation
│   ├── BUILDING.md            # PDF build instructions
│   └── PROFESSIONAL_FORMATTING_SUMMARY.md
│
└── src/                        # Source files for PDF generation
    ├── markdown/              # Source documents
    └── styles/                # CSS stylesheets
```

## Advanced Usage

For detailed information about:
- **Full build process** (extracting from ICC, parsing amendments, combining)
- **Manual pandoc commands**
- **XeLaTeX setup**
- **Troubleshooting**
- **Professional formatting details**

See **[docs/BUILDING.md](docs/BUILDING.md)**

## Common Issues

**Docker not installed?**
```bash
make docker-check  # Shows installation instructions for your OS
```

**Want local installation instead?**
```bash
make install-help  # Shows what to install for your OS
```

**Build errors?**
- Check [docs/BUILDING.md#troubleshooting](docs/BUILDING.md#troubleshooting)
- WeasyPrint CSS warnings are harmless
- XeLaTeX emoji warnings are expected

## Important Legal Information

**⚠️ Disclaimers**
- This is an **UNOFFICIAL** reference created for personal use
- **Official Authority**: Cochise County Development Services maintains official hard copies
- **Always Verify**: Confirm current code adoptions before starting any project
- **No Warranty**: Provided "as-is" without warranty of any kind

**Copyright**
- **2015 IBC**: © International Code Council, Inc. - Extracted from ICC Digital Codes under fair use
- **Local Amendments**: Public domain (government documents)
- **This Compilation**: Personal, non-commercial use only

**Jurisdiction**
- Applies to **unincorporated Cochise County** areas only
- Incorporated cities (Bisbee, Sierra Vista, Douglas, Tombstone, Willcox, Benson) have separate codes

**Always verify with:**

**Cochise County Development Services**
- 📍 1415 Melody Lane, Building F, Bisbee, AZ 85603
- ☎️ (520) 432-9300
- ✉️ developmentservices@cochise.az.gov
- 🌐 www.cochise.az.gov/211/Building-Safety
- Building Official: Paul Esparza (pesparza@cochise.az.gov)

## License

See [LICENSE](LICENSE) for full details.

- **Base Code**: Fair use for personal reference
- **Amendments**: Public domain
- **Compilation**: Non-commercial use only

## Support

- **Code Questions**: Contact Cochise County Development Services (520) 432-9300
- **Project Issues**: Open a [GitHub issue](../../issues)
- **Code Interpretations**: Contact Building Official Paul Esparza

---

**Version**: 1.0 Professional | **Last Updated**: November 2025 | **Status**: Production Ready

**For official code information, always contact Cochise County Development Services**
