# Advanced Building Documentation

This document provides detailed information for advanced users who want to understand the full build process, use manual commands, or troubleshoot issues.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Manual Pandoc Commands](#manual-pandoc-commands)
- [Full Build Process](#full-build-process)
- [Troubleshooting](#troubleshooting)
- [Professional Formatting Details](#professional-formatting-details)
- [Document Contents](#document-contents)

## Prerequisites

### Required Software

```bash
# Python 3.10+
python3 --version  # Should be 3.10 or later

# Pandoc (document converter)
brew install pandoc  # macOS
# or
sudo apt-get install pandoc  # Linux

# PDF Engines (install one or both)
pip3 install weasyprint  # Recommended for most users
```

### Optional: XeLaTeX Setup

For XeLaTeX PDF generation with advanced typography:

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

### Python Dependencies (for full build process)

```bash
pip3 install playwright pypdf weasyprint
python3 -m playwright install chromium
```

## Manual Pandoc Commands

### WeasyPrint PDFs (Recommended)

```bash
# Main building code document
pandoc src/markdown/Cochise_County_Building_Code_2015_IBC_Professional.md \
  -o output/Cochise_County_Building_Code_2015_IBC_Professional_weasyprint.pdf \
  --css=src/styles/weasyprint_style.css \
  --pdf-engine=weasyprint \
  --toc \
  --toc-depth=3

# Quick Reference Guide
pandoc src/markdown/Quick_Reference_Guide.md \
  -o output/Quick_Reference_Guide_weasyprint.pdf \
  --css=src/styles/weasyprint_style.css \
  --pdf-engine=weasyprint
```

### XeLaTeX PDFs (Advanced Typography)

```bash
# Main building code document
pandoc src/markdown/Cochise_County_Building_Code_2015_IBC_Professional.md \
  -o output/Cochise_County_Building_Code_2015_IBC_Professional_xelatex.pdf \
  --metadata-file=src/templates/xelatex_template.yaml \
  --pdf-engine=xelatex \
  --toc \
  --toc-depth=3

# Quick Reference Guide
pandoc src/markdown/Quick_Reference_Guide.md \
  -o output/Quick_Reference_Guide_xelatex.pdf \
  --pdf-engine=xelatex
```

### HTML Version

```bash
pandoc src/markdown/Cochise_County_Building_Code_2015_IBC_Professional.md \
  -o output/Cochise_County_Building_Code_2015_IBC_Professional.html \
  --css=src/styles/weasyprint_style.css \
  --embed-resources \
  --standalone \
  --toc \
  --toc-depth=3 \
  --metadata title="Cochise County Building Code"
```

## Full Build Process

The complete process for building the documents from scratch (extracting from ICC, parsing amendments, etc.).

### Step 1: Extract IBC Content from ICC Website

```bash
python3 scripts/extract_ibc_full.py
```

This script:
- Uses Playwright to extract all 35 IBC chapters from ICC Digital Codes
- Saves chapters to `ibc_chapters/` directory
- Respects ICC servers with 3-second delays between requests
- Takes ~3-4 minutes total
- Creates `extraction_progress.json` for progress tracking

### Step 2: Parse Local Amendments

```bash
python3 scripts/parse_amendments.py
```

This script:
- Extracts text from Cochise County amendment PDFs
- Parses amendments for all 11 codes (IBC, IRC, IPC, IMC, NEC, etc.)
- Creates `data/parsed_amendments.json` with structured data

### Step 3: Build Combined Document

```bash
python3 scripts/build_full_document.py
```

This script:
- Combines all 35 IBC chapters
- Integrates Cochise County amendments
- Adds cover page, disclaimers, and summary
- Creates the combined markdown document

### Step 4: Apply Professional Formatting

```bash
python3 scripts/apply_professional_formatting.py
```

This script:
- Applies professional styling and structure
- Creates amendment boxes with shading
- Enhances section headers
- Generates `src/markdown/Cochise_County_Building_Code_2015_IBC_Professional.md`

### Step 5: Generate PDFs

Use the [Manual Pandoc Commands](#manual-pandoc-commands) above, or:

```bash
make weasyprint  # Generate WeasyPrint PDFs
make xelatex     # Generate XeLaTeX PDFs
make html        # Generate HTML
make everything  # Generate all formats
```

## Troubleshooting

### WeasyPrint CSS Warnings

You may see these warnings (they're harmless):

```
WARNING: Ignored `gap: min(4vw, 1.5em)` at 7:32, invalid value.
WARNING: Ignored `overflow-x: auto` at 8:28, unknown property.
```

**Why**: WeasyPrint doesn't support all CSS3 features. The PDF generates correctly regardless.

**Solution**: These warnings can be safely ignored. If they bother you, use XeLaTeX instead.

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

**Solution**: This is expected behavior. The PDF generates successfully; emojis just don't display as symbols. Use WeasyPrint if emoji rendering is important for your use case.

### Playwright Installation Issues

**Error**: `Executable doesn't exist at ...`

**Solution**:

```bash
python3 -m playwright install chromium
```

### Docker Build Issues

**Error**: Docker daemon not running

**Solution**:
- macOS: Open Docker Desktop application
- Linux: `sudo systemctl start docker`

**Error**: Permission denied

**Solution** (Linux):
```bash
sudo usermod -aG docker $USER
# Log out and back in for changes to take effect
```

## Professional Formatting Details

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

## Output File Specifications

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
| `Quick_Reference_Guide_xelatex.pdf` | 43KB | XeLaTeX version |
| `Quick_Reference_Guide.md` | 8.5KB | Source markdown |

## Tools & Technologies

- **Python 3**: Scripting and automation
- **Playwright**: Browser automation for ICC extraction
- **pypdf**: PDF text extraction
- **Pandoc**: Document format conversion
- **WeasyPrint**: PDF generation engine
- **XeLaTeX**: Advanced PDF typography
- **Docker**: Containerization for reproducible builds
- **Make**: Build automation
- **CSS3**: Professional styling
- **YAML**: Template configuration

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
