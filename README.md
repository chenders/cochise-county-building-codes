# Cochise County Building Code - Professional Documentation

A professionally-formatted building code document combining the 2015 International Building Code (IBC) with Cochise County, Arizona local amendments. Generates print-ready PDFs with visual distinction for local amendments, professional typography, and comprehensive table of contents.

[![License](https://img.shields.io/badge/License-Fair%20Use-blue.svg)](LICENSE)
[![Code](https://img.shields.io/badge/Code-2015%20IBC-green.svg)](https://codes.iccsafe.org/)

## Quick Start

### Recommended: Docker (Zero Installation)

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

## Project Structure

```
building-codes/
├── README.md                   # This file
├── Makefile                    # Build automation
├── Dockerfile                  # Docker containerization
├── docker-compose.yml          # Docker Compose configuration
│
├── docs/                       # Documentation
│   ├── BUILDING.md            # Advanced build instructions
│   ├── CLAUDE.md              # Project specification
│   └── PROFESSIONAL_FORMATTING_SUMMARY.md
│
├── src/                        # Source files
│   ├── markdown/              # Source documents
│   ├── styles/                # CSS stylesheets
│   └── templates/             # Document templates
│
├── data/                       # Parsed amendment data
├── scripts/                    # Build scripts
└── output/                     # Generated PDFs (gitignored)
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
