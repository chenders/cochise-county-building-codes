#!/usr/bin/env python3
"""
Tests for amendment application logic.

Verifies that the amendment utilities correctly:
1. Apply strikethrough/insertion formatting
2. Create proper amendment markers
3. Handle section replacements, deletions, and insertions
4. Produce expected output for IBC and IRC amendments
"""

import pytest
import re
import sys
from pathlib import Path

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))

from amendment_utils import (
    create_amendment_marker,
    wrap_deleted_text,
    wrap_inserted_text,
    clean_nested_tags,
    apply_text_replacement,
    apply_word_deletion,
    generate_report
)


class TestAmendmentMarkers:
    """Test amendment marker generation."""

    def test_basic_marker(self):
        result = create_amendment_marker(1)
        assert result == '**[COCHISE COUNTY AMENDMENT #1]**'

    def test_marker_with_description(self):
        result = create_amendment_marker(5, description='Modified section')
        assert result == '**[COCHISE COUNTY AMENDMENT #5]** Modified section'

    def test_deleted_section_marker(self):
        result = create_amendment_marker(2, deleted=True)
        assert result == '**[COCHISE COUNTY AMENDMENT #2: SECTION DELETED]**'

    def test_inserted_section_marker(self):
        result = create_amendment_marker(10, inserted=True)
        assert result == '**[COCHISE COUNTY AMENDMENT #10 - NEW SUBSECTION]**'

    def test_replaced_section_marker(self):
        result = create_amendment_marker(3, replaced=True)
        assert result == '**[COCHISE COUNTY AMENDMENT #3: SECTION DELETED AND REPLACED]**'


class TestTextFormatting:
    """Test strikethrough and insertion formatting."""

    def test_wrap_deleted_text(self):
        result = wrap_deleted_text('old text')
        assert result == '<del>old text</del>'

    def test_wrap_inserted_text(self):
        result = wrap_inserted_text('new text')
        assert result == '<ins>new text</ins>'

    def test_clean_nested_tags(self):
        text = '<del>already deleted</del> **[COCHISE COUNTY AMENDMENT #1]** text'
        result = clean_nested_tags(text)
        assert '<del>' not in result
        assert '</del>' not in result
        assert 'COCHISE COUNTY AMENDMENT' not in result
        assert 'text' in result

    def test_clean_nested_tags_preserves_content(self):
        text = 'some <ins>inserted</ins> and <del>deleted</del> content'
        result = clean_nested_tags(text)
        assert result == 'some inserted and deleted content'


class TestTextReplacement:
    """Test text replacement operations."""

    def test_simple_replacement(self):
        doc = 'The value is three stories above grade.'
        old_text = 'three'
        new_text = 'two'
        result, success, error = apply_text_replacement(doc, old_text, new_text, 1)

        assert success is True
        assert '<del>three</del>' in result
        assert '<ins>two</ins>' in result
        assert 'COCHISE COUNTY AMENDMENT #1' in result

    def test_replacement_not_found(self):
        doc = 'The value is two stories above grade.'
        old_text = 'three'
        new_text = 'two'
        result, success, error = apply_text_replacement(doc, old_text, new_text, 1)

        assert success is False
        assert 'not found' in error

    def test_specific_occurrence_replacement(self):
        doc = 'first three and second three and third three'
        old_text = 'three'
        new_text = 'two'
        result, success, error = apply_text_replacement(doc, old_text, new_text, 2, occurrence=2)

        assert success is True
        # Should only replace second occurrence
        assert result.count('<del>three</del>') == 1
        assert result.count('<ins>two</ins>') == 1
        # First 'three' should remain unchanged
        assert result.startswith('first three')

    def test_replace_all_occurrences(self):
        doc = 'first three and second three'
        old_text = 'three'
        new_text = 'two'
        result, success, error = apply_text_replacement(doc, old_text, new_text, 1, occurrence=0)

        assert success is True
        assert result.count('<del>three</del>') == 2
        assert result.count('<ins>two</ins>') == 2


class TestWordDeletion:
    """Test word deletion operations."""

    def test_word_deletion(self):
        doc = 'Delete this word from sentence.'
        result, success, error = apply_word_deletion(doc, 'this word', 5)

        assert success is True
        assert '<del>this word</del>' in result
        assert 'COCHISE COUNTY AMENDMENT #5' in result

    def test_word_deletion_not_found(self):
        doc = 'This sentence has no match.'
        result, success, error = apply_word_deletion(doc, 'missing word', 5)

        assert success is False
        assert 'not found' in error


class TestReportGeneration:
    """Test amendment application report generation."""

    def test_successful_report(self):
        applied = ['#1 (Section 101.1)', '#2 (Section 102.1)']
        errors = []
        report = generate_report(applied, errors, 2, 'IBC')

        assert 'RESULTS: 2/2 IBC' in report
        assert 'Successfully Applied:' in report
        assert '#1 (Section 101.1)' in report
        assert 'Success rate: 100.0%' in report

    def test_partial_success_report(self):
        applied = ['#1 (Section 101.1)']
        errors = ['#2 (Section 102.1) - not found']
        report = generate_report(applied, errors, 2, 'IRC')

        assert 'RESULTS: 1/2 IRC' in report
        assert 'Errors (1):' in report
        assert 'Success rate: 50.0%' in report

    def test_empty_report(self):
        report = generate_report([], [], 0, 'Test')
        # Should not raise exception on 0 total amendments
        assert 'RESULTS: 0/0' in report


class TestIBCAmendmentOutput:
    """Test that IBC amendments are correctly applied to the output document."""

    @pytest.fixture
    def ibc_amended_doc(self):
        """Load the amended IBC document."""
        doc_path = Path(__file__).parent.parent / 'output' / 'Cochise_County_IBC_2015_Amended_Complete.md'
        if not doc_path.exists():
            pytest.skip('IBC amended document not found')
        with open(doc_path, 'r') as f:
            return f.read()

    def test_all_amendments_present(self, ibc_amended_doc):
        """Verify all 22 IBC amendments have markers in the document."""
        for i in range(1, 23):
            pattern = rf'COCHISE COUNTY AMENDMENT #{i}[^\d]'
            assert re.search(pattern, ibc_amended_doc), f'Amendment #{i} not found'

    def test_amendment_1_title(self, ibc_amended_doc):
        """Amendment #1 changes title to 'County of Cochise'."""
        assert 'Building Code of the County of Cochise' in ibc_amended_doc

    def test_amendment_2_deleted_section(self, ibc_amended_doc):
        """Amendment #2 deletes property maintenance section."""
        assert 'SECTION DELETED' in ibc_amended_doc
        assert 'Property maintenance' in ibc_amended_doc

    def test_amendment_4_enforcement_agency(self, ibc_amended_doc):
        """Amendment #4 creates Building Safety Division."""
        assert 'Building Safety Division' in ibc_amended_doc
        assert 'Cochise County Development Services Department' in ibc_amended_doc

    def test_strikethrough_formatting(self, ibc_amended_doc):
        """Verify strikethrough tags are present."""
        assert '<del>' in ibc_amended_doc
        assert '</del>' in ibc_amended_doc
        del_count = ibc_amended_doc.count('<del>')
        assert del_count >= 10, f'Expected at least 10 <del> tags, found {del_count}'

    def test_insertion_formatting(self, ibc_amended_doc):
        """Verify insertion tags are present."""
        assert '<ins>' in ibc_amended_doc
        assert '</ins>' in ibc_amended_doc
        ins_count = ibc_amended_doc.count('<ins>')
        assert ins_count >= 10, f'Expected at least 10 <ins> tags, found {ins_count}'

    def test_sprinkler_two_stories(self, ibc_amended_doc):
        """Amendments #12-14 change 'three stories' to 'two stories'."""
        # Should have 'two stories' replacing 'three stories' for F-1, M, S-1
        assert 'two stories above grade plane' in ibc_amended_doc

    def test_gypsum_board_thickness(self, ibc_amended_doc):
        """Amendment #9 changes 1/2-inch to 5/8-inch gypsum board."""
        assert '5/8-inch' in ibc_amended_doc or '5/8"' in ibc_amended_doc


class TestIRCAmendmentOutput:
    """Test that IRC amendments are correctly applied to the output document."""

    @pytest.fixture
    def irc_amended_doc(self):
        """Load the amended IRC document."""
        doc_path = Path(__file__).parent.parent / 'output' / 'Cochise_County_IRC_2015_Amended_Complete.md'
        if not doc_path.exists():
            pytest.skip('IRC amended document not found')
        with open(doc_path, 'r') as f:
            return f.read()

    def test_amendment_markers_present(self, irc_amended_doc):
        """Verify IRC amendments have markers in the document."""
        # Should have most amendments (19/20 expected)
        marker_count = len(re.findall(r'COCHISE COUNTY AMENDMENT #\d+', irc_amended_doc))
        assert marker_count >= 15, f'Expected at least 15 amendment markers, found {marker_count}'

    def test_amendment_1_title(self, irc_amended_doc):
        """Amendment #1 changes title to 'County of Cochise'."""
        assert 'County of Cochise' in irc_amended_doc

    def test_amendment_15_200_amperes(self, irc_amended_doc):
        """Amendment #15 requires 200 amperes minimum service."""
        assert '200 amperes' in irc_amended_doc

    def test_amendment_13_chapter_11_deleted(self, irc_amended_doc):
        """Amendment #13 deletes Chapter 11, uses 2012 IECC."""
        assert '2012' in irc_amended_doc and 'IECC' in irc_amended_doc

    def test_amendment_6_climatic_data(self, irc_amended_doc):
        """Amendment #6 sets specific climatic and geographic criteria."""
        # Should contain references to wind speed, snow load, etc.
        # These values are Cochise-specific
        assert '115' in irc_amended_doc or 'mph' in irc_amended_doc

    def test_strikethrough_formatting(self, irc_amended_doc):
        """Verify strikethrough tags are present."""
        del_count = irc_amended_doc.count('<del>')
        assert del_count >= 5, f'Expected at least 5 <del> tags, found {del_count}'

    def test_insertion_formatting(self, irc_amended_doc):
        """Verify insertion tags are present."""
        ins_count = irc_amended_doc.count('<ins>')
        assert ins_count >= 5, f'Expected at least 5 <ins> tags, found {ins_count}'


class TestAmendmentConsistency:
    """Test consistency between IBC and IRC amendment application."""

    @pytest.fixture
    def both_docs(self):
        """Load both amended documents."""
        base_dir = Path(__file__).parent.parent / 'output'
        ibc_path = base_dir / 'Cochise_County_IBC_2015_Amended_Complete.md'
        irc_path = base_dir / 'Cochise_County_IRC_2015_Amended_Complete.md'

        if not ibc_path.exists() or not irc_path.exists():
            pytest.skip('Amendment documents not found')

        with open(ibc_path, 'r') as f:
            ibc = f.read()
        with open(irc_path, 'r') as f:
            irc = f.read()

        return ibc, irc

    def test_same_marker_format(self, both_docs):
        """Both documents use the same amendment marker format."""
        ibc, irc = both_docs

        # Both should use the same marker pattern
        ibc_markers = set(re.findall(r'COCHISE COUNTY AMENDMENT #', ibc))
        irc_markers = set(re.findall(r'COCHISE COUNTY AMENDMENT #', irc))

        assert len(ibc_markers) > 0
        assert len(irc_markers) > 0
        # Same prefix format
        assert ibc_markers == irc_markers

    def test_same_html_tags(self, both_docs):
        """Both documents use the same HTML tags for formatting."""
        ibc, irc = both_docs

        # Both should use <del> and <ins> tags
        assert '<del>' in ibc
        assert '<del>' in irc
        assert '<ins>' in ibc
        assert '<ins>' in irc

    def test_both_have_county_name(self, both_docs):
        """Both documents mention Cochise County."""
        ibc, irc = both_docs

        assert 'Cochise County' in ibc
        assert 'Cochise County' in irc
        assert 'County of Cochise' in ibc
        assert 'County of Cochise' in irc


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
