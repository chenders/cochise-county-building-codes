#!/usr/bin/env python3
"""
Tests for add_section_links.py module.

Tests the cross-reference linking functionality for building code documents.
"""

import pytest
import sys
from pathlib import Path

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

from add_section_links import (
    extract_section_ids,
    add_anchor_ids,
    add_section_links
)


class TestExtractSectionIds:
    """Tests for extracting section IDs from document content."""

    def test_extract_major_section(self):
        """Test extraction of major SECTION headers."""
        content = """
SECTION R311
MEANS OF EGRESS
"""
        ids = extract_section_ids(content)
        assert 'r311' in ids

    def test_extract_subsection(self):
        """Test extraction of subsection definitions."""
        content = """
R311.1 Means of egress.
R311.2 Egress door.
R311.7.10.1 Details.
"""
        ids = extract_section_ids(content)
        assert 'r311.1' in ids
        assert 'r311.2' in ids
        assert 'r311.7.10.1' in ids

    def test_extract_parent_sections(self):
        """Test that parent sections are auto-added for subsections."""
        content = """
R311.7.10.1 Details.
"""
        ids = extract_section_ids(content)
        # Should have the subsection and its parents
        assert 'r311.7.10.1' in ids
        assert 'r311.7.10' in ids
        assert 'r311.7' in ids
        assert 'r311' in ids

    def test_extract_mechanical_sections(self):
        """Test extraction of M-prefixed sections."""
        content = """
SECTION M1401
M1401.1 General.
"""
        ids = extract_section_ids(content)
        assert 'm1401' in ids
        assert 'm1401.1' in ids

    def test_extract_electrical_sections(self):
        """Test extraction of E-prefixed sections."""
        content = """
E3604.1 Wire size.
"""
        ids = extract_section_ids(content)
        assert 'e3604.1' in ids

    def test_extract_plumbing_sections(self):
        """Test extraction of P-prefixed sections."""
        content = """
P2501.1 Scope.
"""
        ids = extract_section_ids(content)
        assert 'p2501.1' in ids

    def test_extract_gas_sections(self):
        """Test extraction of G-prefixed sections."""
        content = """
SECTION G2401
G2401.1 Scope.
"""
        ids = extract_section_ids(content)
        assert 'g2401' in ids
        assert 'g2401.1' in ids

    def test_extract_table_references(self):
        """Test extraction of table IDs."""
        content = """
Table R301.2(1) Climatic Design Criteria
"""
        ids = extract_section_ids(content)
        assert 'table-r301.2(1)' in ids

    def test_extract_figure_references(self):
        """Test extraction of figure IDs."""
        content = """
Figure R301.2(4)A Wind Speed Map
"""
        ids = extract_section_ids(content)
        assert 'figure-r301.2(4)a' in ids

    def test_no_false_positives(self):
        """Test that regular text is not extracted as section IDs."""
        content = """
This is regular text about R311 requirements.
Not a section definition.
"""
        ids = extract_section_ids(content)
        # Should not find r311 because it's not at the start of a line
        # in proper format
        assert 'r311' not in ids


class TestAddAnchorIds:
    """Tests for adding HTML anchor IDs to section definitions."""

    def test_add_anchor_to_major_section(self):
        """Test adding anchor to SECTION header."""
        content = "SECTION R311\nMEANS OF EGRESS"
        result, count = add_anchor_ids(content)
        assert '<a id="r311"></a>**SECTION R311**' in result
        assert count == 1

    def test_add_anchor_to_subsection(self):
        """Test adding anchor to subsection definition."""
        content = "R311.1 Means of egress.\n\nThe means..."
        result, count = add_anchor_ids(content)
        assert '<a id="r311.1"></a>**R311.1** Means of egress.' in result
        assert count == 1

    def test_add_multiple_anchors(self):
        """Test adding anchors to multiple sections."""
        content = """SECTION R311

R311.1 Means of egress.

R311.2 Egress door.
"""
        result, count = add_anchor_ids(content)
        assert '<a id="r311"></a>**SECTION R311**' in result
        assert '<a id="r311.1"></a>**R311.1**' in result
        assert '<a id="r311.2"></a>**R311.2**' in result
        assert count == 3

    def test_add_anchor_to_table(self):
        """Test adding anchor to table header."""
        content = "Table R301.2(1) Climatic Design Criteria\n"
        result, count = add_anchor_ids(content)
        assert '<a id="table-r301.2(1)"></a>**Table R301.2(1)**' in result
        assert count == 1

    def test_add_anchor_to_figure(self):
        """Test adding anchor to figure header."""
        content = "Figure R301.2(4)A Wind Speed Map\n"
        result, count = add_anchor_ids(content)
        assert '<a id="figure-r301.2(4)a"></a>**Figure R301.2(4)A**' in result
        assert count == 1

    def test_preserve_line_structure(self):
        """Test that line structure is preserved after adding anchors."""
        content = """SECTION R311
MEANS OF EGRESS

R311.1 Means of egress.

The means of egress...
"""
        result, _ = add_anchor_ids(content)
        # Should still have section on its own line
        lines = result.split('\n')
        assert any('SECTION R311' in line and line.count('\n') == 0 for line in lines)

    def test_different_section_prefixes(self):
        """Test anchors for different section prefixes."""
        content = """M1401.1 Mechanical.
E3604.1 Electrical.
P2501.1 Plumbing.
G2401.1 Gas.
"""
        result, count = add_anchor_ids(content)
        assert '<a id="m1401.1"></a>**M1401.1**' in result
        assert '<a id="e3604.1"></a>**E3604.1**' in result
        assert '<a id="p2501.1"></a>**P2501.1**' in result
        assert '<a id="g2401.1"></a>**G2401.1**' in result
        assert count == 4

    def test_bold_existing_anchors(self):
        """Test bolding section numbers that already have anchors from previous runs."""
        content = """<a id="r311.1"></a>R311.1 Means of egress.

<a id="p2904.1"></a>P2904.1 General.
"""
        result, count = add_anchor_ids(content)
        assert '<a id="r311.1"></a>**R311.1** Means of egress.' in result
        assert '<a id="p2904.1"></a>**P2904.1** General.' in result
        assert count == 2

    def test_bold_existing_section_headers(self):
        """Test bolding SECTION headers that already have anchors."""
        content = '<a id="r311"></a>SECTION R311\nMEANS OF EGRESS'
        result, count = add_anchor_ids(content)
        assert '<a id="r311"></a>**SECTION R311**' in result
        assert count == 1

    def test_mixed_new_and_existing_anchors(self):
        """Test processing content with both new sections and pre-existing anchors."""
        content = """SECTION R311
MEANS OF EGRESS

<a id="r311.1"></a>R311.1 Means of egress.

R311.2 Egress door.
"""
        result, count = add_anchor_ids(content)
        # New section gets anchor and bold
        assert '<a id="r311"></a>**SECTION R311**' in result
        # Existing anchor gets bold added
        assert '<a id="r311.1"></a>**R311.1** Means of egress.' in result
        # New subsection gets anchor and bold
        assert '<a id="r311.2"></a>**R311.2** Egress door.' in result
        assert count == 3


class TestAddSectionLinks:
    """Tests for converting section references to clickable links."""

    def test_link_section_reference(self):
        """Test converting 'Section R311' to a link."""
        content = "comply with Section R311."
        valid_ids = {'r311'}
        result, count = add_section_links(content, valid_ids)
        assert '[Section R311](#r311)' in result
        assert count == 1

    def test_link_subsection_reference(self):
        """Test converting 'Section R311.7' to a link."""
        content = "see Section R311.7 for details."
        valid_ids = {'r311', 'r311.7'}
        result, count = add_section_links(content, valid_ids)
        assert '[Section R311.7](#r311.7)' in result
        assert count == 1

    def test_link_multiple_references(self):
        """Test converting multiple section references."""
        content = "Section R311 and Section R312 requirements."
        valid_ids = {'r311', 'r312'}
        result, count = add_section_links(content, valid_ids)
        assert '[Section R311](#r311)' in result
        assert '[Section R312](#r312)' in result
        assert count == 2

    def test_no_link_for_missing_section(self):
        """Test that missing sections are not linked."""
        content = "Section R999 does not exist."
        valid_ids = {'r311'}
        result, count = add_section_links(content, valid_ids)
        assert 'Section R999' in result
        assert '[Section R999]' not in result
        assert count == 0

    def test_link_with_parent_section(self):
        """Test linking to a section that has subsections defined."""
        content = "comply with Section R311."
        valid_ids = {'r311.1', 'r311.2', 'r311'}  # r311 parent exists
        result, count = add_section_links(content, valid_ids)
        assert '[Section R311](#r311)' in result
        assert count == 1

    def test_link_table_reference(self):
        """Test converting Table references to links."""
        content = "values in Table R301.2(1)."
        valid_ids = {'table-r301.2(1)'}
        result, count = add_section_links(content, valid_ids)
        assert '[Table R301.2(1)](#table-r301.2(1))' in result
        assert count == 1

    def test_link_figure_reference(self):
        """Test converting Figure references to links."""
        content = "see Figure R301.2(4)A."
        valid_ids = {'figure-r301.2(4)a'}
        result, count = add_section_links(content, valid_ids)
        assert '[Figure R301.2(4)A](#figure-r301.2(4)a)' in result
        assert count == 1

    def test_sections_plural_form(self):
        """Test that 'Sections' (plural) is also linked."""
        content = "Sections R311 applies."
        valid_ids = {'r311'}
        result, count = add_section_links(content, valid_ids)
        assert '[Sections R311](#r311)' in result
        assert count == 1

    def test_preserve_surrounding_text(self):
        """Test that surrounding text is preserved."""
        content = "The stairway shall comply with the requirements of Section R311.7 for residential construction."
        valid_ids = {'r311.7'}
        result, count = add_section_links(content, valid_ids)
        expected = "The stairway shall comply with the requirements of [Section R311.7](#r311.7) for residential construction."
        assert result == expected
        assert count == 1

    def test_mechanical_section_link(self):
        """Test linking M-prefixed sections."""
        content = "See Section M2105.28 for testing."
        valid_ids = {'m2105.28'}
        result, count = add_section_links(content, valid_ids)
        assert '[Section M2105.28](#m2105.28)' in result
        assert count == 1

    def test_electrical_section_link(self):
        """Test linking E-prefixed sections."""
        content = "per Section E3604."
        valid_ids = {'e3604'}
        result, count = add_section_links(content, valid_ids)
        assert '[Section E3604](#e3604)' in result
        assert count == 1

    def test_no_double_linking(self):
        """Test that already-linked text is not double-linked."""
        content = "comply with [Section R311](#r311)."
        valid_ids = {'r311'}
        result, count = add_section_links(content, valid_ids)
        # Should not create nested links
        assert '[[Section' not in result
        # The count might be 1 since the pattern still matches, but structure preserved
        assert 'Section R311' in result


class TestIntegration:
    """Integration tests combining extraction, anchoring, and linking."""

    def test_full_workflow(self):
        """Test the complete workflow of processing a document."""
        content = """SECTION R311
MEANS OF EGRESS

R311.1 Means of egress.

Buildings shall have means of egress per Section R311.

R311.2 Egress door.

The door shall comply with Section R311.1 requirements.

Table R301.2(1) Design Criteria

See Table R301.2(1) for values.
"""
        # Step 1: Extract section IDs
        valid_ids = extract_section_ids(content)
        assert 'r311' in valid_ids
        assert 'r311.1' in valid_ids
        assert 'r311.2' in valid_ids
        assert 'table-r301.2(1)' in valid_ids

        # Step 2: Add anchor IDs
        content_with_anchors, anchor_count = add_anchor_ids(content)
        assert anchor_count >= 4  # At least the main sections
        assert '<a id="r311"></a>**SECTION R311**' in content_with_anchors
        assert '<a id="r311.1"></a>**R311.1**' in content_with_anchors

        # Step 3: Add section links
        final_content, link_count = add_section_links(content_with_anchors, valid_ids)
        assert link_count >= 3  # At least the references
        assert '[Section R311](#r311)' in final_content
        assert '[Section R311.1](#r311.1)' in final_content
        assert '[Table R301.2(1)](#table-r301.2(1))' in final_content

    def test_r325_4_example_from_screenshot(self):
        """Test the exact example from the user's screenshot."""
        content = """R325.4 Means of egress.

The means of egress for mezzanines shall comply with the applicable provisions of Section R311.

R325.5 Openness.

SECTION R311
MEANS OF EGRESS

R311.1 Title.
"""
        valid_ids = extract_section_ids(content)
        content_with_anchors, _ = add_anchor_ids(content)
        final_content, link_count = add_section_links(content_with_anchors, valid_ids)

        # Check that R325.4 has an anchor with bold section number
        assert '<a id="r325.4"></a>**R325.4** Means of egress.' in final_content

        # Check that Section R311 is now a link
        assert '[Section R311](#r311)' in final_content
        assert link_count >= 1

    def test_deeply_nested_sections(self):
        """Test handling of deeply nested section numbers."""
        content = """R311.7.10.1 Spiral stairway details.

See Section R311.7.10.1 for requirements.
"""
        valid_ids = extract_section_ids(content)
        # Should have nested section and parents
        assert 'r311.7.10.1' in valid_ids
        assert 'r311.7.10' in valid_ids
        assert 'r311.7' in valid_ids
        assert 'r311' in valid_ids

        content_with_anchors, _ = add_anchor_ids(content)
        final_content, link_count = add_section_links(content_with_anchors, valid_ids)

        assert '<a id="r311.7.10.1"></a>**R311.7.10.1**' in final_content
        assert '[Section R311.7.10.1](#r311.7.10.1)' in final_content


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
