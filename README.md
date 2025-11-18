# Cochise County Building Code Reference

Automated extraction and processing of 2015 International Building Codes with Cochise County, Arizona local amendments. Generates professional PDF and HTML documentation with visual amendment markers.

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Poetry](https://img.shields.io/badge/Poetry-Package%20Manager-blue.svg)](https://python-poetry.org/)
[![WeasyPrint](https://img.shields.io/badge/PDF-WeasyPrint-green.svg)](https://weasyprint.org/)

![Screenshot of IRC PDF](./docs/images/irc_pdf_screenshot.png)

## Features

- **Complete Code Coverage** - Full extraction of IBC and IRC with all chapters and sections
- **Professional PDFs** - Print-ready documents with headers, footers, and table of contents
- **100% Amendment Application** - All Cochise County amendments successfully applied
- **Visual Amendment Markers** - Red strikethrough deletions, green highlighted insertions
- **Cross-Reference Links** - Clickable section references throughout documents
- **Docker Support** - Reproducible builds without local setup

## Current Status

**Completed:**
- ✅ **IBC (International Building Code)** - Full code + 21 local amendments
- ✅ **IRC (International Residential Code)** - Full code + 20 local amendments
- ✅ Professional PDF generation with complete styling
- ✅ 137 automated tests passing

**Planned (Adopted Codes):**

⏳ IPC (International Plumbing Code)
- Local Amendments: Yes (water conservation requirements)
- Source: https://codes.iccsafe.org
- Publisher: ICC

⏳ IMC (International Mechanical Code)
- Local Amendments: Yes (HVAC system requirements)
- Source: https://codes.iccsafe.org
- Publisher: ICC

⏳ IFC (International Fire Code)
- Local Amendments: Yes (fire pump rooms, fire lanes)
- Source: https://codes.iccsafe.org
- Publisher: ICC

⏳ IFGC (International Fuel Gas Code)
- Source: https://codes.iccsafe.org
- Publisher: ICC

⏳ IEBC (International Existing Building Code)
- Note: For renovation/alteration projects
- Source: https://codes.iccsafe.org
- Publisher: ICC

⏳ NEC (National Electrical Code - 2014)
- Status: County deliberately adopted 2014 instead of 2015 version
- Source: https://nfpa.org/codes-and-standards/free-access
- Note: Different publisher than ICC codes, requires (free?) NFPA account
- Publisher: NFPA (National Fire Protection Association)

⏳ IECC (International Energy Conservation Code - 2012)
- Status: Adopted (older version than 2015)
- Source: https://codes.iccsafe.org
- Note: County deliberately chose 2012 over 2015 for cost/practicality
- Publisher: ICC

⏳ ISPSC (International Swimming Pool and Spa Code)
- Local Amendments: Yes (barrier heights, depth thresholds)
- Note: Replaced swimming pool sections in IRC/IBC
- Source: https://codes.iccsafe.org
- Publisher: ICC


## Quick Start

```bash
# Install dependencies
poetry install
poetry run playwright install chromium

# Install pre-commit hooks (optional but recommended)
poetry run pre-commit install --hook-type pre-push
poetry run pre-commit install --hook-type pre-commit

# Generate professional PDFs
poetry run python scripts/generate_professional_pdf.py IBC
poetry run python scripts/generate_professional_pdf.py IRC

# Run tests
poetry run pytest tests/ -v
```

## Generated Documents

The project generates professional PDF and HTML documents in the `output/` directory:

- `Cochise_County_IBC_2015_Professional.pdf` (2.9 MB) - Complete IBC with amendments
- `Cochise_County_IRC_2015_Professional.pdf` (2.6 MB) - Complete IRC with amendments
- Matching HTML versions with embedded CSS styling

Each document includes:
- Full base code text from ICC Digital Codes
- All Cochise County local amendments inline
- Table of contents with clickable navigation
- Professional headers/footers with page numbers
- Visual amendment markers (red strikethrough, green insertions)

## Example Output

```markdown
**[COCHISE COUNTY AMENDMENT #12]**

R311.7.8.2 Treads. The minimum tread depth shall be <del>10 inches</del> <ins>11 inches</ins>.
```

PDF rendering shows deletions in red with strikethrough and insertions in green with underline.

## Documentation

- **[Architecture](docs/ARCHITECTURE.md)** - Project structure and data flow
- **[Building](docs/BUILDING.md)** - Detailed build instructions
- **[Contributing](docs/CONTRIBUTING.md)** - How to contribute
- **[Data Quality](docs/DATA_QUALITY.md)** - Validation report (97.6% match rate)

## Requirements

- Python 3.10+
- [Poetry](https://python-poetry.org/docs/#installation) (dependency management)
- Pandoc (document conversion)
- WeasyPrint (PDF generation)

**Quick install (macOS):**
```bash
brew install pandoc python3
pip3 install weasyprint
```

## Project Structure

```
building-codes/
├── scripts/          # 40 Python processing tools
├── data/             # JSON data (amendments, extracted sections)
├── tests/            # pytest test suite
├── src/              # Source markdown and CSS
├── output/           # Generated files (gitignored)
└── docs/             # Documentation
```

## Legal Notice

**This is an UNOFFICIAL reference.** Always verify with:

**Cochise County Development Services**
1415 Melody Lane, Building F, Bisbee, AZ 85603
(520) 432-9300 | developmentservices@cochise.az.gov

- Base codes: © International Code Council (fair use)
- Local amendments: Public domain
- Applies to unincorporated Cochise County only

## License

See [LICENSE](LICENSE.md) for details.
