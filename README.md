# Cochise County Building Code Reference

Automated extraction and processing of 2015 International Building Codes with Cochise County, Arizona local amendments. Generates professional PDF and HTML documentation with visual amendment markers.

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Poetry](https://img.shields.io/badge/Poetry-Package%20Manager-blue.svg)](https://python-poetry.org/)
[![WeasyPrint](https://img.shields.io/badge/PDF-WeasyPrint-green.svg)](https://weasyprint.org/)

## Features

- **11 Building Codes** - IBC, IRC, IPC, IMC, IFC, IEBC, IFGC, NEC, IECC, ISPSC, TINY
- **124 Local Amendments** - Parsed and cross-referenced
- **Visual Formatting** - Strikethrough deletions, highlighted insertions
- **Cross-Reference Links** - Clickable section references
- **Docker Support** - Reproducible builds without local setup

## Quick Start

```bash
# Install dependencies
poetry install
poetry run playwright install chromium

# Process documents
make codes-process

# Generate PDF (requires weasyprint)
make weasyprint

# Or use Docker
make docker
```

## Example Output

```markdown
**[COCHISE COUNTY AMENDMENT #12]**

R311.7.8.2 Treads. The minimum tread depth shall be <del>10 inches</del> <ins>11 inches</ins>.
```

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
├── scripts/          # 37 Python processing tools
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

---

**Version 2.0** | November 2025 | [Report Issues](../../issues)
