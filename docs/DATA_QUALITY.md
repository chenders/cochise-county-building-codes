# Data Quality Report

## Validation Summary

**Overall Score: 97.6%** (121/124 amendments matched to base code)

## Code-by-Code Breakdown

| Code | Amendments | Match Rate | Notes |
|------|------------|------------|-------|
| IBC | 22 | 100% | Full coverage |
| IRC | 18 | 94.4% | 1 chapter-level reference |
| IPC | 12 | 100% | Full coverage |
| NEC | 18 | 94.4% | NFPA auth required |
| ISPSC | 11 | 100% | Full coverage |
| IEBC | 9 | 100% | Full coverage |
| IMC | 8 | 100% | Full coverage |
| IFC | 8 | 100% | Full coverage |
| IECC | 8 | 100% | Full coverage |
| IFGC | 7 | 100% | Full coverage |
| TINY | 3 | 66.7% | Non-standard sections |

## Outstanding Issues

### 1. NEC Base Code (18 amendments)
**Issue**: NFPA 70 requires authentication for full text access
**Impact**: Amendment text available but not merged with base code
**Resolution**: Requires NFPA subscription or manual entry

### 2. IRC Chapter 11 Reference
**Issue**: Amendment refers to entire chapter, not specific section
**Impact**: Cannot auto-apply to single section
**Resolution**: Manual review required

### 3. TINY House "About this appendix"
**Issue**: Non-standard section reference
**Impact**: Not a numbered code section
**Resolution**: Informational only, no code modification needed

## Validation Process

Run the validation script:
```bash
poetry run python scripts/validate_amendments.py
```

This checks:
1. Amendment section numbers match base code sections
2. All required fields present (number, section, text)
3. Code type categorization is correct
4. No duplicate amendments

## Data Structure

### parsed_amendments.json

```json
{
  "IBC": {
    "name": "International Building Code",
    "amendments": [
      {
        "number": "1",
        "section": "101.1",
        "text": "Amendment text...",
        "page": 1
      }
    ]
  },
  "IRC": {
    "name": "International Residential Code",
    "amendments": [...]
  }
}
```

### Extracted Code Sections (ibc_sections.json)

```json
{
  "sections": {
    "101.1": {
      "title": "Title",
      "content": "Full section text..."
    }
  },
  "metadata": {
    "code": "IBC",
    "year": "2015",
    "extracted_date": "2025-11-17"
  }
}
```

## Known Limitations

1. **Partial Extraction**: Some sections may be truncated due to ICC page structure
2. **Table Formatting**: Complex tables may not render perfectly
3. **Figure References**: Images/diagrams not extracted (text only)
4. **Cross-Code References**: Links between different codes not yet automated

## Improving Data Quality

To improve validation scores:

1. **Manual Review**: Check unmatched amendments against printed code books
2. **Section Normalization**: Handle variant section numbering (e.g., parenthetical subsections)
3. **NFPA Integration**: Obtain NEC base code text for amendment application
4. **Edge Cases**: Document non-standard section references

## Re-running Validation

After making corrections:

```bash
# Update parsed_amendments.json
# Then run:
poetry run python scripts/validate_amendments.py > data/validation_report.json
```

The validation report will be saved to `data/validation_report.json`.
