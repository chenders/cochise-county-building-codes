# Contributing Guide

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/chenders/cochise-county-building-codes.git
   cd building-codes
   ```

3. Install dependencies:
   ```bash
   poetry install
   poetry run playwright install chromium
   ```

4. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Workflow

### Running Tests

```bash
# All tests
poetry run pytest tests/ -v

# Specific test module
poetry run pytest tests/test_amendments.py -v

# With coverage
poetry run pytest tests/ --cov=scripts
```

### Code Style

- Follow PEP 8 for Python code
- Use type hints where practical
- Add docstrings for public functions
- **Preserve exact amendment text** - never paraphrase legal language

Example:
```python
def apply_amendment(section_id: str, amendment_text: str) -> str:
    """Apply a single amendment to a base code section.

    Args:
        section_id: Section identifier (e.g., "R311.7.8.2")
        amendment_text: Raw amendment text from county resolution

    Returns:
        Modified section text with amendment markers
    """
    pass
```

### Linting

```bash
# Check for errors
flake8 scripts/ --select=E9,F63,F7,F82

# Full lint (warnings)
flake8 scripts/ --max-line-length=127
```

## Common Tasks

### Adding a New Code Type

1. Create extraction script in `scripts/`:
   ```bash
   cp scripts/extract_ibc_sections.py scripts/extract_newcode_sections.py
   ```

2. Update extraction logic for the new code's URL structure

3. Add amendment application script:
   ```bash
   cp scripts/apply_all_ibc_amendments.py scripts/apply_all_newcode_amendments.py
   ```

4. Add tests in `tests/`

5. Update `data/parsed_amendments.json` if needed

### Improving Amendment Parsing

1. Check `scripts/parse_amendments.py`
2. Verify regex patterns match amendment format
3. Test with:
   ```bash
   poetry run python scripts/parse_amendments.py --dry-run
   ```

### Adding Cross-Reference Links

1. Edit `scripts/add_section_links.py`
2. Add new section patterns if needed
3. Run tests:
   ```bash
   poetry run pytest tests/test_section_links.py -v
   ```

## Pull Request Process

1. Ensure all tests pass:
   ```bash
   poetry run pytest tests/ -v
   ```

2. Update documentation if needed

3. Commit with clear messages:
   ```bash
   git commit -m "Add support for IMC amendment extraction"
   ```

4. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

5. Open a Pull Request against `main` branch

6. Describe your changes clearly in the PR description

## PR Checklist

- [ ] Tests pass locally
- [ ] New tests added for new functionality
- [ ] Code follows project style guidelines
- [ ] Documentation updated (if applicable)
- [ ] Amendment text preserved exactly (no paraphrasing)
- [ ] No generated files committed (output/ is gitignored)

## Reporting Issues

When opening an issue, include:

1. **Description** of the problem
2. **Steps to reproduce**
3. **Expected behavior**
4. **Actual behavior**
5. **Environment** (OS, Python version, Poetry version)

## Architecture Decisions

Before making significant changes, consider:

1. **Data Accuracy**: Building codes are legal documents - accuracy is critical
2. **Reproducibility**: Builds should be deterministic
3. **Separation of Concerns**: Keep extraction, processing, and generation separate
4. **Testability**: All logic should be testable

## Questions?

- Check existing issues for similar questions
- Open a new issue with the "question" label
- See [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
