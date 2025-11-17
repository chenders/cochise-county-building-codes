# GitHub Copilot Instructions for Cochise County Building Codes Project

## Project Overview

This project extracts 2015 International Building Codes from ICC Digital Codes, applies Cochise County local amendments, and generates combined PDF documents using WeasyPrint. The codebase processes legal/regulatory content that must maintain exact accuracy.

## Critical Constraints

- **Python environment**: Always use `poetry run python` for script execution, never bare `python3`
- **PDF engine**: WeasyPrint only. Do not suggest XeLaTeX, wkhtmltopdf, or other PDF engines
- **Web scraping**: Use Playwright with JavaScript rendering for ICC/municipal code sites. These sites require JS execution
- **Data accuracy**: Building code text must be preserved exactly. Never paraphrase, summarize, or modify extracted code text
- **File outputs**: All generated files go in `output/` directory which is gitignored

## Code Patterns

### Amendment Formatting (HTML in Markdown)
```html
<!-- Deleted text from base code -->
<del class="amendment">Original text being removed</del>

<!-- Added text from local amendment -->
<ins class="amendment">New text being added</ins>

<!-- Complete section replacement -->
<div class="amendment-block">
  <p class="amendment-note">Amended by Cochise County Resolution 21-15</p>
  <!-- amended content -->
</div>
```

### Cross-Reference Linking
```markdown
<!-- Section anchors -->
<a id="section-903.2.1"></a>
### 903.2.1 Group A

<!-- Cross-reference links -->
See [Section 903.2.1](#section-903.2.1)
```

### Python Script Structure
```python
#!/usr/bin/env python3
"""
Script description and purpose.
"""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

def main():
    # Scripts should be runnable standalone
    pass

if __name__ == "__main__":
    main()
```

## File Naming Conventions

- Extraction scripts: `extract_{code_type}_sections.py` or `extract_{code_type}_full.py`
- Markdown output: `Cochise_County_{CODE}_2015_Amended_Complete.md`
- HTML output: `Cochise_County_{CODE}_2015_Amended_Complete.html`
- PDF output: `Cochise_County_{CODE}_2015_Amended_Complete.pdf`
- JSON data: `{code_type}_sections.json` in `data/` directory

## Build Commands

```bash
# Process code sections (extraction + amendment application)
make codes-process

# Generate HTML from processed markdown
make html

# Generate PDF using WeasyPrint
make weasyprint

# Full pipeline
make all
```

## Testing Patterns

```bash
# Validate JSON data integrity
poetry run python -m pytest tests/ -v

# Check HTML generation
make html && ls -lh output/*.html

# Verify PDF generation (check file size, should be >1MB for full codes)
make weasyprint && ls -lh output/*.pdf
```

## Common Mistakes to Avoid

1. **Do not** use pip directly - use Poetry (`poetry add`, `poetry install`)
2. **Do not** suggest LaTeX-based solutions - project uses WeasyPrint exclusively
3. **Do not** assume static HTML scraping will work - ICC sites need JavaScript execution
4. **Do not** hardcode paths - use Path objects and relative paths from project root
5. **Do not** modify amendment text - preserve legal language exactly as written
6. **Do not** generate files outside `output/` directory

## Dependencies

Key packages managed via Poetry:
- `weasyprint` - PDF generation from HTML/CSS
- `playwright` - Browser automation for JS-heavy sites
- `beautifulsoup4` - HTML parsing
- `pypdf` - PDF merging and manipulation
- `markdown` - Markdown to HTML conversion

## Project-Specific Terminology

- **Base code**: Original 2015 International Building Code text
- **Local amendments**: Cochise County modifications per Resolution 21-15
- **IRC**: International Residential Code
- **IBC**: International Building Code
- **IPC**: International Plumbing Code
- **IMC**: International Mechanical Code
- **IFC**: International Fire Code
