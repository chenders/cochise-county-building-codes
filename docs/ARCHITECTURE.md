# Project Architecture

## Overview

This document describes the technical architecture of the Cochise County Building Codes project.

## Data Flow

```
ICC Digital Codes → Playwright extraction → JSON data (data/)
                                              ↓
Cochise County amendments → parse_amendments.py → parsed_amendments.json
                                              ↓
Combined processing → markdown with amendments (output/)
                                              ↓
Pandoc + WeasyPrint → HTML and PDF documents
```

## Directory Structure

```
building-codes/
├── README.md                    # Quick start guide
├── CLAUDE.md                    # AI assistant instructions
├── pyproject.toml               # Poetry dependencies
├── Makefile                     # Build automation
├── Dockerfile                   # WeasyPrint containerization
├── docker-compose.yml           # Container orchestration
│
├── .github/
│   ├── copilot-instructions.md  # GitHub Copilot custom instructions
│   └── workflows/               # CI/CD pipelines
│       ├── ci.yml               # Testing and linting
│       ├── build.yml            # Document generation
│       ├── release.yml          # Release automation
│       └── docker.yml           # Container validation
│
├── data/                        # JSON data files
│   ├── parsed_amendments.json   # 124 structured county amendments
│   ├── ibc_sections.json        # Extracted IBC base code sections
│   ├── irc_sections.json        # Extracted IRC base code sections
│   └── ...                      # Other code section files
│
├── scripts/                     # Python processing tools (40 scripts)
│   ├── extract_*.py             # ICC Digital Codes extraction (Playwright)
│   ├── apply_all_*_amendments.py # Amendment application
│   ├── clean_historical_prompts.py # ICC artifact removal
│   ├── add_section_links.py     # Cross-reference linking
│   ├── amendment_utils.py       # Shared amendment formatting
│   ├── extraction_utils.py      # Shared extraction utilities
│   └── validate_amendments.py   # Data quality validation
│
├── tests/                       # pytest test suite (7 modules, 137 tests)
│   ├── test_amendments.py       # Amendment application logic
│   ├── test_section_links.py    # Cross-reference linking
│   ├── test_amendment_html_tags.py # HTML tag integrity
│   ├── test_styling.py          # PDF styling and CSS generation
│   ├── test_workflows.py        # GitHub workflow configuration validation
│   └── ...
│
├── src/
│   ├── markdown/                # Source markdown documents
│   └── styles/                  # CSS for WeasyPrint
│
├── docs/                        # Documentation
│   ├── ARCHITECTURE.md          # This file
│   ├── BUILDING.md              # Build instructions
│   ├── CONTRIBUTING.md          # Contribution guide
│   └── DATA_QUALITY.md          # Data validation details
│
└── output/                      # Generated artifacts (gitignored)
    ├── *.md                     # Processed markdown
    ├── *.html                   # HTML documents
    └── *.pdf                    # PDF documents
```

## Core Scripts

### Extraction Scripts

| Script | Purpose |
|--------|---------|
| `extract_ibc_sections.py` | Extract IBC sections from ICC Digital Codes |
| `extract_ibc_full.py` | Extract complete IBC with all chapters |
| `extract_irc_full.py` | Extract complete IRC with all chapters |
| `compile_irc_markdown.py` | Compile IRC chapters into structured markdown |
| `extract_ipc_sections.py` | Extract IPC plumbing code sections |
| `extraction_utils.py` | Shared async Playwright utilities |

### Amendment Processing

| Script | Purpose |
|--------|---------|
| `parse_amendments.py` | Parse county amendment PDF text into JSON |
| `apply_all_ibc_amendments.py` | Apply amendments to IBC base code |
| `apply_all_irc_amendments.py` | Apply amendments to IRC base code |
| `amendment_utils.py` | Formatting utilities (strikethrough, insertions) |

### Document Enhancement

| Script | Purpose |
|--------|---------|
| `clean_historical_prompts.py` | Remove ICC web artifacts (INSIGHTS, breadcrumbs) |
| `add_section_links.py` | Add anchor IDs and cross-reference links |
| `validate_amendments.py` | Cross-check amendments against base code |

## Amendment Formatting

Amendments use HTML tags embedded in markdown:

```markdown
**[COCHISE COUNTY AMENDMENT #12]**

R311.7.8.2 Treads. The minimum tread depth shall be <del>10 inches</del> <ins>11 inches</ins>.
```

Rendered as:
- `<del>` - Strikethrough for deleted text
- `<ins>` - Highlighted for inserted text
- `**[COCHISE COUNTY AMENDMENT #N]**` - Bold marker

## Section ID Formats

| Code Type | Pattern | Example |
|-----------|---------|---------|
| IRC | `R###.#` | R311.7.10.1 |
| IBC | Numeric | 101.2 |
| Electrical | `E####.#` | E3901.7 |
| Plumbing | `P####.#` | P2903.9.4 |
| Mechanical | `M####.#` | M1411.3.1 |
| Fuel Gas | `G####.#` | G2427.6.4 |

## Build Pipeline

1. **Extract** - Playwright fetches base code from ICC (JavaScript rendering required)
2. **Parse** - Amendment text parsed into structured JSON
3. **Apply** - Amendments merged with base code (strikethrough/insertion formatting)
4. **Clean** - ICC web artifacts removed (breadcrumbs, INSIGHTS blocks)
5. **Link** - Cross-references converted to clickable anchors
6. **Generate** - Pandoc converts to HTML, WeasyPrint generates PDF

## Dependencies

### Python (via Poetry)

**Requirements:** Python 3.10+, Poetry 2.1.3+

```toml
playwright >= 1.56.0    # Browser automation for ICC extraction
requests >= 2.32.5      # HTTP client
beautifulsoup4 >= 4.14.2 # HTML parsing
markdown >= 3.10        # Markdown processing
pytest >= 9.0.1         # Testing framework
pyyaml >= 6.0           # YAML parsing for workflow validation
pre-commit >= 4.0.0     # Git hooks for local CI/CD checks
flake8 >= 7.0.0         # Python linting
```

**Project Configuration:**
- Package mode: Disabled (scripts-only project)
- Python version: ^3.10 (3.10 or later required)
- Poetry version: 2.1.3 (CI/CD environments)

### System Tools

- **pandoc** - Document conversion
- **weasyprint** - PDF generation
- **docker** - Containerized builds (optional)

## Testing

**Test Coverage: 137 tests across 7 modules**

Test suite covers:
- Amendment application logic (`test_amendments.py`)
- Cross-reference link generation (`test_section_links.py`)
- HTML tag integrity - no unclosed tags (`test_amendment_html_tags.py`)
- ICC artifact cleanup (`test_clean_historical_prompts.py`, `test_breadcrumb_cleanup.py`)
- CSS styling validation (`test_styling.py`)
- GitHub workflow configuration (`test_workflows.py`) - **Prevents regression of PDF styling issues**

**Critical Workflow Tests:**
The `test_workflows.py` module validates that the release workflow correctly includes CSS styling in HTML generation. This prevents PDFs from being generated without professional formatting. The test ensures:
- HTML generation includes `--css=src/styles/weasyprint_style.css`
- HTML generation includes `--embed-resources` flag
- CSS file exists and contains proper @page rules

Run tests:
```bash
poetry run pytest tests/ -v
```

## Pre-commit Hooks

Git hooks ensure all CI/CD checks pass locally before pushing to remote:

**Pre-push hooks** (run before `git push`):
- Full pytest test suite (137 tests)
- Workflow configuration validation
- Python syntax validation
- Flake8 linting (errors and style)
- JSON data validation
- Project structure verification

**Pre-commit hooks** (run before `git commit`):
- File formatting and cleanup
- Large file prevention (>5MB)
- Private key detection
- Prevent direct commits to main/master

Install hooks:
```bash
poetry run pre-commit install --hook-type pre-push
poetry run pre-commit install --hook-type pre-commit
```

Run manually:
```bash
# Test pre-push hooks
poetry run pre-commit run --hook-stage pre-push --all-files

# Test pre-commit hooks
poetry run pre-commit run --all-files
```

## GitHub Actions

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `ci.yml` | Push/PR to main/dev | Tests, linting, validation |
| `build.yml` | Push to main | Generate HTML/PDF documents |
| `release.yml` | Tag `v*` | Create release with professionally styled PDFs |
| `docker.yml` | Docker file changes | Validate container configuration |

**Release Workflow Critical Configuration:**
The `release.yml` workflow MUST include CSS styling when generating HTML:
```yaml
--css=src/styles/weasyprint_style.css \
--embed-resources \
```
This ensures PDFs have professional formatting (headers, footers, page numbers, proper typography). The `test_workflows.py` test suite validates this configuration to prevent regression.
