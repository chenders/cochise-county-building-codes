# Cochise County Building Code - Professional Documentation Project

A comprehensive, professionally-formatted building code document combining the 2015 International Building Code (IBC) with Cochise County, Arizona local amendments.

[![License](https://img.shields.io/badge/License-Fair%20Use-blue.svg)](LICENSE)
[![Code](https://img.shields.io/badge/Code-2015%20IBC-green.svg)](https://codes.iccsafe.org/)

## Overview

This project creates a professional-grade reference document for the Cochise County Building Code by:
- Extracting content from the ICC Digital Codes platform (2015 IBC)
- Parsing Cochise County local amendments from municipal code documents
- Combining them into a single, well-formatted document
- Generating professional PDFs with proper styling and typography

## Features

- **Professional Formatting**: Matches ICC and municipal code publication standards
- **Visual Amendment Distinction**: Shaded boxes clearly identify local amendments
- **Multiple Output Formats**:
  - WeasyPrint PDFs (3.0MB) - Fast, clean generation
  - XeLaTeX PDFs (3.4MB) - Advanced typography
  - HTML (2.7MB) - Web viewing with CSS styling
- **Quick Reference Guide**: Contractor-friendly summary of critical requirements
- **Cross-Reference Index**: Easy navigation between sections
- **Print-Ready**: Headers, footers, page numbers, table of contents

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Full Build Process](#full-build-process)
- [Output Files](#output-files)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## Prerequisites

### Required Software

```bash
# Python 3.x
python3 --version  # Should be 3.7 or later

# Pandoc (document converter)
brew install pandoc  # macOS
# or
sudo apt-get install pandoc  # Linux

# PDF Engines (install one or both)
pip3 install weasyprint  # Recommended for most users
```

### Optional: XeLaTeX Setup

For XeLaTeX PDF generation (optional):

```bash
# macOS: Install MacTeX or BasicTeX
brew install --cask mactex  # Full (~4GB)
# or
brew install --cask basictex  # Minimal (~100MB)

# Install required LaTeX packages
sudo tlmgr update --self
sudo tlmgr install lastpage fancyhdr xcolor colortbl mdframed \
                   tabularx booktabs longtable titlesec pgf zref
```

### Python Dependencies

```bash
pip3 install playwright pypdf weasyprint
python3 -m playwright install chromium
```

## Quick Start

### Easiest Method: Using Docker (Zero Installation)

If you have Docker installed, you can build PDFs without installing any other dependencies:

```bash
make docker
```

This will:
- Build a Docker container with all necessary tools (pandoc, weasyprint)
- Generate PDFs inside the container
- Save the PDFs to your local directory
- No local installation of pandoc, python, or weasyprint needed!

Other Docker commands:
```bash
make docker-check  # Check if Docker is installed
make docker-full   # Build with XeLaTeX support (larger image)
make docker-html   # Build HTML version
```

**Install Docker** (if needed):
- macOS: `brew install --cask docker` or download from [docker.com](https://www.docker.com/products/docker-desktop)
- Linux: `sudo apt-get install docker.io`
- Windows: Download from [docker.com](https://www.docker.com/products/docker-desktop)

### Alternative: Using Make (Local Installation)

If you prefer to install tools locally, just run:

```bash
make
```

This will:
- Automatically detect which tools you have installed (pandoc, weasyprint, xelatex)
- Prompt you with installation instructions for any missing dependencies
- Build PDFs using the best available method

Other useful commands:
```bash
make check        # Check what tools are installed
make install-help # Show installation instructions
make weasyprint   # Generate WeasyPrint PDFs specifically
make xelatex      # Generate XeLaTeX PDFs specifically
make everything   # Generate all possible formats
make help         # Show all available targets
```

### Alternative: Manual Pandoc Commands

If you prefer to run pandoc directly or need more control:

#### WeasyPrint (Recommended)

```bash
# Main building code document
pandoc Cochise_County_Building_Code_2015_IBC_Professional.md \
  -o Cochise_County_Building_Code_2015_IBC_Professional_weasyprint.pdf \
  --css=weasyprint_style.css \
  --pdf-engine=weasyprint \
  --toc \
  --toc-depth=3

# Quick Reference Guide
pandoc Quick_Reference_Guide.md \
  -o Quick_Reference_Guide_weasyprint.pdf \
  --css=weasyprint_style.css \
  --pdf-engine=weasyprint
```

#### XeLaTeX (Advanced Typography)

```bash
# Main building code document
pandoc Cochise_County_Building_Code_2015_IBC_Professional.md \
  -o Cochise_County_Building_Code_2015_IBC_Professional_xelatex.pdf \
  --metadata-file=xelatex_template.yaml \
  --pdf-engine=xelatex \
  --toc \
  --toc-depth=3

# Quick Reference Guide
pandoc Quick_Reference_Guide.md \
  -o Quick_Reference_Guide_xelatex.pdf \
  --pdf-engine=xelatex
```

#### HTML Version

```bash
pandoc Cochise_County_Building_Code_2015_IBC_Professional.md \
  -o Cochise_County_Building_Code_2015_IBC_Professional.html \
  --css=weasyprint_style.css \
  --embed-resources \
  --standalone \
  --toc \
  --toc-depth=3 \
  --metadata title="Cochise County Building Code"
```

## Full Build Process

### Step 1: Extract IBC Content from ICC Website

```bash
python3 extract_ibc_full.py
```

This script:
- Uses Playwright to extract all 35 IBC chapters from ICC Digital Codes
- Saves chapters to `ibc_chapters/` directory
- Respects ICC servers with 3-second delays between requests
- Takes ~3-4 minutes total
- Creates `extraction_progress.json` for progress tracking

### Step 2: Parse Local Amendments

```bash
python3 parse_amendments.py
```

This script:
- Extracts text from Cochise County amendment PDFs
- Parses amendments for all 11 codes (IBC, IRC, IPC, IMC, NEC, etc.)
- Creates `parsed_amendments.json` with structured data

### Step 3: Build Combined Document

```bash
python3 build_full_document.py
```

This script:
- Combines all 35 IBC chapters
- Integrates Cochise County amendments
- Adds cover page, disclaimers, and summary
- Creates `Cochise_County_Building_Code_2015_IBC.md`

### Step 4: Apply Professional Formatting

```bash
python3 apply_professional_formatting.py
```

This script:
- Applies professional styling and structure
- Creates amendment boxes with shading
- Enhances section headers
- Generates `Cochise_County_Building_Code_2015_IBC_Professional.md`

### Step 5: Generate PDFs

Use the [Quick Start](#quick-start) commands to generate final PDFs.

## Output Files

### Main Documents

| File | Format | Size | Engine | Best For |
|------|--------|------|--------|----------|
| `*_weasyprint.pdf` | PDF | 3.0MB | WeasyPrint | General use, printing |
| `*_xelatex.pdf` | PDF | 3.4MB | XeLaTeX | Advanced typography |
| `*.html` | HTML | 2.7MB | - | Web viewing, searching |
| `*.md` | Markdown | 2.5MB | - | Editing, version control |

### Quick Reference Guides

| File | Size | Description |
|------|------|-------------|
| `Quick_Reference_Guide_weasyprint.pdf` | 531KB | Contractor quick reference |
| `Quick_Reference_Guide_XeLaTeX.pdf` | 43KB | XeLaTeX version |
| `Quick_Reference_Guide.md` | 8.5KB | Source markdown |

## Project Structure

```
building-codes/
├── README.md                   # Project documentation
├── Makefile                    # Build automation
├── Dockerfile                  # Docker containerization
├── docker-compose.yml          # Docker Compose configuration
├── .gitignore                  # Git ignore patterns
├── .dockerignore               # Docker ignore patterns
│
├── docs/                       # Documentation
│   ├── CLAUDE.md              # Project specification
│   └── PROFESSIONAL_FORMATTING_SUMMARY.md
│
├── src/                        # Source files
│   ├── markdown/              # Source documents
│   │   ├── Cochise_County_Building_Code_2015_IBC_Professional.md
│   │   ├── Quick_Reference_Guide.md
│   │   └── Cross_Reference_Index.md
│   ├── styles/                # CSS stylesheets
│   │   ├── weasyprint_style.css
│   │   └── professional_style.css
│   └── templates/             # Document templates
│       ├── xelatex_template.yaml
│       └── professional_template.yaml
│
├── data/                       # Parsed data
│   └── parsed_amendments.json
│
├── scripts/                    # Build scripts
│   ├── extract_ibc_full.py
│   ├── parse_amendments.py
│   ├── build_full_document.py
│   ├── apply_professional_formatting.py
│   └── ... (additional utility scripts)
│
└── output/                     # Generated files (gitignored)
    ├── *_weasyprint.pdf
    ├── *_xelatex.pdf
    └── *.html
```

## Professional Formatting Features

### Typography Standards

- **Body Text**: Times New Roman 12pt, 1.4 line spacing
- **Headers**: Hierarchical sizing (20pt/16pt/14pt/12pt)
- **Page Layout**: 1.25" left margin (binding), 1" top/bottom/right
- **Headers/Footers**: Running headers with chapter names, page numbering
- **Table of Contents**: Multi-level TOC (3-4 levels deep)

### Amendment Visual Distinction

All Cochise County amendments are clearly marked with:
- **Shaded boxes**: Light gray background (#f5f5f5)
- **Borders**: 2pt solid dark gray (#666)
- **Headers**: Bold **[COCHISE COUNTY AMENDMENT]** labels
- **Page-break avoidance**: Amendments stay together on pages

### Quick Reference Guide Contents

- Top 10 critical amendments contractors must know
- Climatic design criteria (wind speed, snow load, seismic, frost depth)
- Permit requirements checklist
- Code comparison tables (Base IBC vs. Cochise County)
- Emergency contact information
- Symbol and notation key

## Troubleshooting

### WeasyPrint CSS Warnings

You may see these warnings (they're harmless):

```
WARNING: Ignored `gap: min(4vw, 1.5em)` at 7:32, invalid value.
WARNING: Ignored `overflow-x: auto` at 8:28, unknown property.
```

**Why**: WeasyPrint doesn't support all CSS3 features. The PDF generates correctly.

**Solution**: Ignore these warnings or use XeLaTeX instead.

### XeLaTeX Missing Packages

**Error**: `LaTeX Error: File 'lastpage.sty' not found`

**Solution**:

```bash
# Install missing package
sudo tlmgr install lastpage

# Or install all required packages at once
sudo tlmgr install lastpage fancyhdr xcolor colortbl mdframed \
                   tabularx booktabs longtable titlesec pgf zref
```

### XeLaTeX Emoji Warnings

**Warning**: `Missing character: There is no 🚰 (U+1F6B0) in font`

**Why**: XeLaTeX cannot render emojis with default fonts.

**Solution**: This is expected. The PDF generates successfully; emojis just don't display. Use WeasyPrint if emoji rendering matters.

### Playwright Installation Issues

**Error**: `Executable doesn't exist at ...`

**Solution**:

```bash
python3 -m playwright install chromium
```

## Document Contents

### Cover Section
- Title and effective date
- Important disclaimers and copyright notices
- Instructions for use
- Contact information

### Cochise County Summary
- All adopted codes (IBC, IRC, IPC, IMC, NEC, IFC, IFGC, IEBC, IECC, ISPSC)
- Climatic and geographic design criteria (wind, snow, seismic, frost)
- Key amendment highlights

### 2015 International Building Code
All 35 chapters:
1. Scope and Administration
2. Definitions
3. Use and Occupancy Classification
4. Special Detailed Requirements
5. General Building Heights and Areas
6. Types of Construction
7. Fire and Smoke Protection Features
8. Interior Finishes
9. Fire Protection Systems
10. Means of Egress
11. Accessibility
12. Interior Environment
13. Energy Efficiency
14. Exterior Walls
15. Roof Assemblies and Rooftop Structures
16. Structural Design
17. Special Inspections and Tests
18. Soils and Foundations
19. Concrete
20. Aluminum
21. Masonry
22. Steel
23. Wood
24. Glass and Glazing
25. Gypsum Board and Plaster
26. Plastic
27. Electrical
28. Mechanical Systems
29. Plumbing Systems
30. Elevators and Conveying Systems
31. Special Construction
32. Encroachments Into Public Right-of-Way
33. Safeguards During Construction
34. Reserved
35. Referenced Standards

### Comprehensive Amendments
- Full text of all Cochise County amendments
- Organized by code (IBC, IRC, IPC, IMC, NEC, IEBC, IFC, IECC, IFGC, ISPSC)
- Appendix Q Tiny Houses (2018 IRC)

## Important Legal Information

### Disclaimers

- **Unofficial Document**: This is an UNOFFICIAL reference created for personal use only
- **Official Authority**: Cochise County Development Services maintains official hard copies
- **Always Verify**: Verify current code adoptions before beginning any project
- **No Warranty**: Provided "as-is" without warranty of any kind

### Copyright

- **Base Code**: 2015 IBC © International Code Council, Inc.
- **Source**: Extracted from ICC Digital Codes free viewer under fair use
- **Local Amendments**: Public domain (government documents)
- **This Compilation**: Personal, non-commercial use only

### Verification

Always verify with:

**Cochise County Development Services**
- Address: 1415 Melody Lane, Building F, Bisbee, AZ 85603
- Phone: (520) 432-9300
- Email: developmentservices@cochise.az.gov
- Website: www.cochise.az.gov/211/Building-Safety
- Building Official: Paul Esparza (pesparza@cochise.az.gov)

### Incorporated Cities

Cochise County codes apply only to **unincorporated areas**. Incorporated cities (Bisbee, Sierra Vista, Douglas, Tombstone, Willcox, Benson) maintain their own separate codes.

## Project Statistics

- **Development Time**: ~8-10 hours
- **Documents Created**: 7 professional files
- **Content**: 35 IBC Chapters, 100+ Amendments
- **Lines of Text**: 50,000+
- **File Sizes**:
  - Markdown: 2.5MB
  - HTML: 2.7MB
  - PDF: 3.0-3.4MB
- **Code Lines**: 800+ (Python + CSS + YAML)

## Contributing

This is a personal reference project, but suggestions are welcome:

1. Verify against official sources first
2. Open an issue describing the problem/suggestion
3. Include specific section references
4. For code contributions, maintain existing style and structure

## Changelog

### Version 1.0 (November 2025)
- Initial professional formatting implementation
- WeasyPrint and XeLaTeX PDF generation
- Quick Reference Guide created
- Cross-reference index added
- Professional styling with ICC standards
- Multi-format output (MD, HTML, PDF)

## Tools & Technologies

- **Python 3**: Scripting and automation
- **Playwright**: Browser automation for ICC extraction
- **pypdf**: PDF text extraction
- **Pandoc**: Document format conversion
- **WeasyPrint**: PDF generation engine
- **XeLaTeX**: Advanced PDF typography
- **CSS3**: Professional styling
- **YAML**: Template configuration

## License

- **Base Code (2015 IBC)**: © International Code Council, Inc. - Fair use for personal reference
- **Local Amendments**: Public domain (government documents)
- **This Compilation**: Personal, non-commercial use only

See [LICENSE](LICENSE) for details.

## Acknowledgments

- **International Code Council (ICC)** - Publishers of 2015 IBC
- **Cochise County Development Services** - For making amendments publicly available
- **Python Community** - For excellent libraries
- **Pandoc** - For document conversion capabilities

## Support

For questions about:
- **Cochise County Codes**: Contact Cochise County Development Services (520) 432-9300
- **This Project**: Open a GitHub issue
- **Code Interpretations**: Contact Building Official Paul Esparza

---

**Last Updated**: November 2025
**Version**: 1.0 Professional
**Status**: Production Ready

**For official code information, always contact Cochise County Development Services**
