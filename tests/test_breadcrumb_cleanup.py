#!/usr/bin/env python3
"""Tests for ICC breadcrumb navigation cleanup in extracted content."""

import sys
import os
import pytest
import re

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from clean_historical_prompts import clean_icc_breadcrumbs, clean_historical_prompts


class TestBreadcrumbCleaning:
    """Test ICC breadcrumb removal functionality."""

    def test_removes_irc_breadcrumb(self):
        """Should remove IRC breadcrumb navigation."""
        content = """Some content before

Codes / I-Codes / 2015 International Residential Code (IRC)
Chapter 1 Scope and Administration

More content after."""
        cleaned, count = clean_icc_breadcrumbs(content)
        assert count == 1
        assert 'Codes / I-Codes' not in cleaned
        assert 'Chapter 1 Scope and Administration' in cleaned

    def test_removes_ibc_breadcrumb(self):
        """Should remove IBC breadcrumb navigation."""
        content = """Codes / I-Codes / 2015 International Building Code (IBC)
Chapter 5 General Building Heights and Areas"""
        cleaned, count = clean_icc_breadcrumbs(content)
        assert count == 1
        assert 'Codes / I-Codes' not in cleaned
        assert 'Chapter 5' in cleaned

    def test_removes_multiple_breadcrumbs(self):
        """Should remove all breadcrumb occurrences."""
        content = """================================================================================

Codes / I-Codes / 2015 International Residential Code (IRC)
Chapter 1 content here

================================================================================

Codes / I-Codes / 2015 International Residential Code (IRC)
Chapter 2 content here

================================================================================

Codes / I-Codes / 2015 International Residential Code (IRC)
Chapter 3 content here"""
        cleaned, count = clean_icc_breadcrumbs(content)
        assert count == 3
        assert 'Codes / I-Codes' not in cleaned

    def test_handles_variations_in_spacing(self):
        """Should handle breadcrumbs with varied spacing."""
        content = """Codes/I-Codes/2015 International Plumbing Code (IPC)
Chapter content

Codes  /  I-Codes  /  2015 International Mechanical Code (IMC)
More content"""
        cleaned, count = clean_icc_breadcrumbs(content)
        assert count == 2
        assert 'Codes' not in cleaned or 'I-Codes' not in cleaned

    def test_preserves_other_content(self):
        """Should not remove non-breadcrumb content."""
        content = """# Important Section

This is regular content about building codes.
It mentions the International Building Code.
Reference: 2015 IBC Section 101.1

Some more text here."""
        cleaned, count = clean_icc_breadcrumbs(content)
        assert count == 0
        assert cleaned == content

    def test_removes_breadcrumb_with_trailing_newline(self):
        """Should handle breadcrumbs with trailing newlines."""
        content = """Codes / I-Codes / 2015 International Fire Code (IFC)

Chapter 1 content starts here."""
        cleaned, count = clean_icc_breadcrumbs(content)
        assert count == 1
        assert cleaned.strip().startswith('Chapter 1')

    def test_integrated_cleaning_includes_breadcrumbs(self):
        """The main clean_historical_prompts function should also clean breadcrumbs."""
        content = """You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss

Codes / I-Codes / 2015 International Residential Code (IRC)
Chapter 1 content"""
        cleaned, count = clean_historical_prompts(content)
        # Should remove both the historical prompt and the breadcrumb
        assert count == 2
        assert 'Historical version' not in cleaned
        assert 'Codes / I-Codes' not in cleaned
        assert 'Chapter 1' in cleaned


class TestGeneratedFilesNoBreadcrumbs:
    """Test that generated markdown files don't contain ICC breadcrumbs."""

    def test_irc_markdown_no_breadcrumbs(self):
        """IRC markdown should not contain ICC breadcrumb navigation."""
        md_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.md'
        )
        if not os.path.exists(md_file):
            pytest.skip("IRC markdown file not found")

        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Pattern for ICC breadcrumbs
        pattern = r'Codes\s*/\s*I-Codes\s*/\s*\d{4}\s+International'
        matches = re.findall(pattern, content)

        assert len(matches) == 0, (
            f"Found {len(matches)} ICC breadcrumb(s) in IRC markdown. "
            f"First occurrence around: {content[content.find(matches[0]):content.find(matches[0])+100] if matches else ''}"
        )

    def test_ibc_markdown_no_breadcrumbs(self):
        """IBC markdown should not contain ICC breadcrumb navigation."""
        md_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IBC_2015.md'
        )
        if not os.path.exists(md_file):
            pytest.skip("IBC markdown file not found")

        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()

        pattern = r'Codes\s*/\s*I-Codes\s*/\s*\d{4}\s+International'
        matches = re.findall(pattern, content)

        assert len(matches) == 0, (
            f"Found {len(matches)} ICC breadcrumb(s) in IBC markdown."
        )

    def test_irc_html_no_breadcrumbs(self):
        """IRC HTML should not contain ICC breadcrumb navigation."""
        html_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.html'
        )
        if not os.path.exists(html_file):
            pytest.skip("IRC HTML file not found")

        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check for breadcrumb patterns
        assert 'Codes / I-Codes' not in content, (
            "Found ICC breadcrumb navigation in IRC HTML"
        )

    def test_ibc_html_no_breadcrumbs(self):
        """IBC HTML should not contain ICC breadcrumb navigation."""
        html_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IBC_2015.html'
        )
        if not os.path.exists(html_file):
            pytest.skip("IBC HTML file not found")

        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()

        assert 'Codes / I-Codes' not in content, (
            "Found ICC breadcrumb navigation in IBC HTML"
        )


class TestCodeVariants:
    """Test breadcrumb removal for different code types."""

    @pytest.mark.parametrize("code_name,abbrev", [
        ("Residential", "IRC"),
        ("Building", "IBC"),
        ("Plumbing", "IPC"),
        ("Mechanical", "IMC"),
        ("Fire", "IFC"),
        ("Fuel Gas", "IFGC"),
    ])
    def test_removes_various_code_breadcrumbs(self, code_name, abbrev):
        """Should remove breadcrumbs for all ICC code types."""
        content = f"Codes / I-Codes / 2015 International {code_name} Code ({abbrev})\nContent here"
        cleaned, count = clean_icc_breadcrumbs(content)
        assert count == 1
        assert 'Codes / I-Codes' not in cleaned
        assert 'Content here' in cleaned
