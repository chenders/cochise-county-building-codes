# Claude Code Instructions for Building Codes Project

## Project Overview
Cochise County Building Codes reference system combining 2015 International Code Series (11 codes) with 124 local amendments into professional PDF/HTML documentation for contractors and residents.

## Critical Conventions
- **Use Poetry, not pip** - All Python dependencies managed via `pyproject.toml`
- **Use Playwright** for JavaScript-heavy content extraction from ICC Digital Codes
- **Git branches**: `main` (default), `dev` (development)
- **WeasyPrint only** - No XeLaTeX support (removed for simplicity)
- **Output directory is gitignored** - All generated files go in `output/`, not tracked
- **Python 3.10+** required

## Project Architecture

### Data Flow
```
ICC Digital Codes → Playwright extraction → JSON data (data/)
                                              ↓
Cochise County amendments → parse_amendments.py → parsed_amendments.json
                                              ↓
Combined processing → markdown with amendments (output/)
                                              ↓
Pandoc + WeasyPrint → HTML and PDF documents
```

### Key Directories
- `data/` - JSON files: extracted code sections, parsed amendments, validation reports
- `scripts/` - 40+ Python processing scripts
- `tests/` - pytest test modules (7 modules, ~137 tests)
- `src/markdown/` - Source markdown documents
- `src/styles/` - CSS for WeasyPrint PDF generation
- `output/` - **Generated artifacts (gitignored)** - PDFs, HTML, markdown
- `.github/workflows/` - CI/CD pipelines

## Essential Scripts

### Code Extraction
- `extract_ibc_sections.py`, `extract_irc_full.py` - Playwright-based ICC extraction
- `extraction_utils.py` - Shared async extraction utilities

### Amendment Processing
- `parse_amendments.py` - Parse county amendment text into structured JSON
- `apply_all_ibc_amendments.py`, `apply_all_irc_amendments.py` - Apply amendments to base code
- `amendment_utils.py` - Core formatting utilities (strikethrough, insertions, markers)

### Document Enhancement
- `clean_historical_prompts.py` - Remove ICC web artifacts (INSIGHTS, breadcrumbs, etc.)
- `add_section_links.py` - Add anchor IDs and cross-reference links with **bold section headers**

### Validation
- `validate_amendments.py` - Cross-check amendments against base code (97.6% match rate)

## Build System (Makefile)

### Primary Targets
```bash
make codes-process    # Process IRC and IBC documents (clean → links)
make codes-complete   # Full build + tests
make irc-all         # IRC pipeline: clean → links → HTML → PDF
make ibc-all         # IBC pipeline: clean → links → HTML → PDF
make docker          # Build via Docker (WeasyPrint only)
make check           # Verify dependencies
```

### Processing Pipeline
1. `irc-clean` / `ibc-clean` - Remove ICC artifacts
2. `irc-links` / `ibc-links` - Add cross-reference links and bold sections
3. `irc-html` / `ibc-html` - Generate HTML with TOC
4. `irc-pdf` / `ibc-pdf` - Generate PDF via WeasyPrint

## Testing
```bash
poetry run pytest tests/ -v
# or
python3 -m pytest tests/ -v --tb=short
```

Test modules cover:
- Section cross-reference linking (`test_section_links.py`)
- Amendment application logic (`test_amendments.py`)
- HTML tag integrity (`test_amendment_html_tags.py`)
- ICC artifact cleanup (`test_clean_historical_prompts.py`, `test_breadcrumb_cleanup.py`)
- PDF styling and CSS generation (`test_styling.py`)
- GitHub workflow configuration (`test_workflows.py`) - Prevents regression of PDF styling issues

## Pre-commit Hooks

Pre-commit hooks are configured to run CI/CD checks locally before pushing:

**Pre-PUSH Hooks** (run before `git push`):
- Full pytest suite (137 tests)
- Workflow validation tests
- Python syntax checks
- Flake8 linting (errors and style)
- JSON validation
- Project structure verification

**Pre-COMMIT Hooks** (run before `git commit`):
- File formatting (trailing whitespace, end of file)
- Large file prevention
- Private key detection
- Prevent commits to main/master

**Installation** (already done if you ran `poetry install`):
```bash
poetry install
poetry run pre-commit install --hook-type pre-push
poetry run pre-commit install --hook-type pre-commit
```

**Manual execution**:
```bash
# Run all pre-push hooks
poetry run pre-commit run --hook-stage pre-push --all-files

# Run all pre-commit hooks
poetry run pre-commit run --all-files
```

## Amendment Formatting Conventions

### Markers
```
**[COCHISE COUNTY AMENDMENT #N]**
[COCHISE COUNTY AMENDMENT #N: SECTION DELETED]
[COCHISE COUNTY AMENDMENT #N: SECTION DELETED AND REPLACED]
```

### Text Changes
- Deleted text: `<del>old text</del>`
- Inserted text: `<ins>new text</ins>`
- Combined in markdown, rendered in HTML/PDF with proper styling

### Section ID Formats
- IRC: `R###.#` (e.g., R311.7.10.1)
- IBC: Numeric (e.g., 101.2)
- Electrical: `E####.#`
- Plumbing: `P####.#`
- Mechanical: `M####.#`
- Fuel Gas: `G####.#`

## Common Pitfalls

### Data Quality
- Not all 124 amendments match base code (97.6% validation)
- ICC artifacts must be cleaned before processing (INSIGHTS, breadcrumbs, historical prompts)
- Section numbers need normalization (R-prefix variations, parenthetical subsections)

### Build Issues
- **Memory**: Large documents need split-markdown approach (`build_pdf_split_markdown.py`)
- **Dependencies**: Makefile targets have order dependencies (clean → links → html → pdf)
- **Bytecode**: Use `PYTHONDONTWRITEBYTECODE=1` to prevent `.pyc` files

### Amendment Application
- Clean existing tags before reapplication (`clean_nested_tags()`)
- Handle section replacement carefully (need next section pattern)
- Some amendments are general modifications without specific sections

## GitHub Workflows

### CI (`ci.yml`)
- Runs tests on push to `main`/`dev`
- Validates Python syntax and JSON data files
- Checks code quality

### Build (`build.yml`)
- Generates HTML documents on code changes
- PDF generation available via manual trigger
- Validates output file integrity

### Release (`release.yml`)
- Triggers on version tags (`v*`)
- Builds IRC/IBC PDFs and HTML with professional CSS styling
- **CRITICAL**: HTML generation MUST include `--css=src/styles/weasyprint_style.css --embed-resources`
- Creates distribution ZIP with checksums
- Publishes GitHub Release
- **NOTE**: `test_workflows.py` validates CSS inclusion to prevent unstyled PDFs

### Docker (`docker.yml`)
- Validates Dockerfile and docker-compose
- Tests Docker image build
- Lints with hadolint

## Dependencies

### Python (via Poetry)
```
playwright >= 1.56.0
requests >= 2.32.5
beautifulsoup4 >= 4.14.2
markdown >= 3.10
pytest >= 9.0.1
pyyaml >= 6.0
pre-commit >= 4.0.0
flake8 >= 7.0.0
```

### System Tools
- **pandoc** - Document conversion (required)
- **weasyprint** - PDF generation (required for PDFs)
- **docker** - Container builds (optional)

## Quick Reference

### Common Tasks
```bash
# Run tests
poetry run pytest tests/ -v

# Process codes
make codes-process

# Generate PDF via Docker (no local deps needed)
make docker

# Validate amendment matching
python3 scripts/validate_amendments.py

# Clean ICC artifacts from markdown
python3 scripts/clean_historical_prompts.py output/Cochise_County_IRC_2015.md

# Add cross-reference links
python3 scripts/add_section_links.py output/Cochise_County_IRC_2015.md
```

### Key Data Files
- `data/parsed_amendments.json` - All 124 county amendments
- `data/ibc_sections.json` - Extracted IBC sections
- `data/irc_sections.json` - Extracted IRC sections
- `data/validation_report.json` - Amendment validation metrics

### Important Numbers
- 11 total codes adopted
- 124 local amendments
- 97.6% amendment validation match rate
- ~3 MB typical PDF size
- 137 pytest tests across 7 modules

## Code Review Checklist
When reviewing changes:
1. Tests pass (`poetry run pytest`)
2. No bytecode files committed
3. Output directory not tracked
4. Amendment markers follow convention
5. HTML tags are balanced (`<del>`/`<ins>`)
6. Section links work correctly
7. Makefile dependencies maintained
