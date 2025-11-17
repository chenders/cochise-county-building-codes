#!/usr/bin/env python3
"""Tests for historical version prompt cleaning."""

import sys
import os
import pytest

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from clean_historical_prompts import clean_historical_prompts


class TestCleanHistoricalPrompts:
    """Test cleaning of ICC web UI historical version prompts."""

    def test_removes_single_prompt(self):
        """Should remove a single historical version prompt."""
        content = """Some code section here.
You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss
More content after."""
        cleaned, count = clean_historical_prompts(content)
        assert count == 1
        assert "Historical version" not in cleaned
        assert "Yes\nNo, Dismiss" not in cleaned
        assert "Some code section here." in cleaned
        assert "More content after." in cleaned

    def test_removes_multiple_prompts(self):
        """Should remove multiple historical version prompts."""
        content = """Section 101.1
You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss
Content in between.
You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss
Section 102.1"""
        cleaned, count = clean_historical_prompts(content)
        assert count == 2
        assert "Historical version" not in cleaned
        assert "Section 101.1" in cleaned
        assert "Content in between." in cleaned
        assert "Section 102.1" in cleaned

    def test_handles_leading_whitespace(self):
        """Should handle prompts with leading whitespace."""
        content = """Section text.
   You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss
Next section."""
        cleaned, count = clean_historical_prompts(content)
        assert count == 1
        assert "Historical version" not in cleaned

    def test_handles_trailing_whitespace(self):
        """Should handle prompts with trailing whitespace on lines."""
        content = """Section text.
You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss
Next section."""
        cleaned, count = clean_historical_prompts(content)
        assert count == 1
        assert "Historical version" not in cleaned

    def test_no_prompts_returns_zero_count(self):
        """Should return zero count when no prompts are found."""
        content = """This is clean content.
No historical version prompts here.
Just regular code text."""
        cleaned, count = clean_historical_prompts(content)
        assert count == 0
        assert cleaned == content

    def test_empty_content(self):
        """Should handle empty content."""
        content = ""
        cleaned, count = clean_historical_prompts(content)
        assert count == 0
        assert cleaned == ""

    def test_preserves_similar_but_different_text(self):
        """Should not remove text that is similar but not the exact pattern."""
        content = """This talks about viewing Historical versions.
You are viewing a different version.
No, Dismiss button available.
Yes button here too."""
        cleaned, count = clean_historical_prompts(content)
        assert count == 0
        assert cleaned == content

    def test_real_world_example_from_irc(self):
        """Test with actual pattern found in IRC extraction."""
        content = """R301.2.1.1 Design criteria.
Construction in regions where the
You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss
basic wind speed exceeds 115 mph shall be designed in accordance."""
        cleaned, count = clean_historical_prompts(content)
        assert count == 1
        assert "Historical version" not in cleaned
        assert "R301.2.1.1 Design criteria." in cleaned
        assert "Construction in regions" in cleaned
        assert "basic wind speed exceeds 115 mph" in cleaned

    def test_preserves_line_structure(self):
        """Should preserve the general line structure after removal."""
        content = """Line 1
You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss
Line 2
Line 3"""
        cleaned, count = clean_historical_prompts(content)
        assert count == 1
        # Check that Line 1, 2, 3 are all preserved in order
        assert "Line 1" in cleaned
        assert "Line 2" in cleaned
        assert "Line 3" in cleaned
        # Verify order is preserved
        assert cleaned.index("Line 1") < cleaned.index("Line 2") < cleaned.index("Line 3")

    def test_consecutive_prompts(self):
        """Should handle consecutive prompts without content between."""
        content = """Start
You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss
You are viewing a Historical version of this title. Do you want to view the most recent version?
Yes
No, Dismiss
End"""
        cleaned, count = clean_historical_prompts(content)
        assert count == 2
        assert "Historical version" not in cleaned
        assert "Start" in cleaned
        assert "End" in cleaned


class TestIntegration:
    """Integration tests for historical version prompt cleaning."""

    def test_cleaned_irc_file_has_no_prompts(self):
        """Verify the cleaned IRC markdown file has no historical version prompts."""
        irc_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.md'
        )
        if os.path.exists(irc_file):
            with open(irc_file, 'r', encoding='utf-8') as f:
                content = f.read()
            _, count = clean_historical_prompts(content)
            assert count == 0, f"Found {count} historical version prompts in IRC file"

    def test_cleaned_ibc_file_has_no_prompts(self):
        """Verify the cleaned IBC markdown file has no historical version prompts."""
        ibc_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IBC_2015.md'
        )
        if os.path.exists(ibc_file):
            with open(ibc_file, 'r', encoding='utf-8') as f:
                content = f.read()
            _, count = clean_historical_prompts(content)
            assert count == 0, f"Found {count} historical version prompts in IBC file"
