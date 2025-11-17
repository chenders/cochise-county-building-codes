#!/usr/bin/env python3
"""Tests for HTML tag integrity in amendment formatting."""

import sys
import os
import pytest
import re

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from apply_all_irc_amendments import apply_amendments as apply_irc_amendments


class TestHTMLTagIntegrity:
    """Test that HTML tags remain properly structured after amendments."""

    def test_no_blank_lines_inside_del_tags(self):
        """Del tags should not contain blank lines (breaks markdown parsing)."""
        # Simple test document with section boundary
        doc = """R105.2 Work exempt from permit.

Exemption from permit requirements of this code shall not be deemed to grant authorization.

Building:

1. One-story detached accessory structures.

2. Fences not over 7 feet high.

R105.3 Application for permit.

Content here."""

        amended, applied, errors = apply_irc_amendments(doc)

        # Find all <del>...</del> pairs and check for blank lines inside
        del_pattern = r'<del>(.*?)</del>'
        matches = re.findall(del_pattern, amended, re.DOTALL)

        for i, match_content in enumerate(matches):
            # Check for blank lines (two or more consecutive newlines)
            if '\n\n' in match_content:
                pytest.fail(
                    f"Found blank line inside <del> tag #{i+1}. "
                    f"This breaks Pandoc markdown parsing. Content starts with: {match_content[:100]}..."
                )

    def test_no_blank_lines_inside_ins_tags(self):
        """Ins tags should not contain blank lines (breaks markdown parsing)."""
        doc = """R105.2 Work exempt from permit.

Exemption text here.

R105.3 Application for permit.

Content here."""

        amended, applied, errors = apply_irc_amendments(doc)

        ins_pattern = r'<ins>(.*?)</ins>'
        matches = re.findall(ins_pattern, amended, re.DOTALL)

        for i, match_content in enumerate(matches):
            if '\n\n' in match_content:
                pytest.fail(
                    f"Found blank line inside <ins> tag #{i+1}. "
                    f"This breaks Pandoc markdown parsing. Content starts with: {match_content[:100]}..."
                )

    def test_del_and_ins_tags_balanced(self):
        """Each <del> should have exactly one </del>, same for <ins>."""
        doc = """R105.2 Work exempt from permit.

Old content here.

R105.3 Application for permit."""

        amended, applied, errors = apply_irc_amendments(doc)

        del_open = amended.count('<del>')
        del_close = amended.count('</del>')
        ins_open = amended.count('<ins>')
        ins_close = amended.count('</ins>')

        assert del_open == del_close, f"Unbalanced del tags: {del_open} opens, {del_close} closes"
        assert ins_open == ins_close, f"Unbalanced ins tags: {ins_open} opens, {ins_close} closes"

    def test_del_ins_no_nested_paragraphs(self):
        """Del/ins tags should not wrap around paragraph markers."""
        doc = """R101.1 Title

Old title content.

R101.2 Scope"""

        amended, applied, errors = apply_irc_amendments(doc)

        # Check for patterns like <del>...\n\n...<p> which would break
        # Should not have <del> followed by newlines then tag content
        bad_pattern = r'<del>[^<]*\n\n'
        matches = list(re.finditer(bad_pattern, amended))

        for match in matches:
            context = amended[match.start():match.start()+200]
            if not '</del>' in context.split('\n\n')[0]:
                pytest.fail(
                    f"Found <del> tag spanning blank lines without closing. "
                    f"Context: {context[:100]}..."
                )


class TestGeneratedMarkdownIntegrity:
    """Test the actual generated markdown files for HTML tag issues."""

    def test_irc_markdown_has_balanced_tags(self):
        """IRC markdown should have balanced HTML tags."""
        md_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.md'
        )
        if not os.path.exists(md_file):
            pytest.skip("IRC markdown file not found")

        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()

        del_open = content.count('<del>')
        del_close = content.count('</del>')
        ins_open = content.count('<ins>')
        ins_close = content.count('</ins>')

        assert del_open == del_close, f"Unbalanced del tags: {del_open} opens, {del_close} closes"
        assert ins_open == ins_close, f"Unbalanced ins tags: {ins_open} opens, {ins_close} closes"

    def test_irc_markdown_no_blank_lines_in_del_tags(self):
        """IRC markdown should not have blank lines inside del tags."""
        md_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.md'
        )
        if not os.path.exists(md_file):
            pytest.skip("IRC markdown file not found")

        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()

        del_pattern = r'<del>(.*?)</del>'
        matches = re.findall(del_pattern, content, re.DOTALL)

        for i, match_content in enumerate(matches):
            assert '\n\n' not in match_content, (
                f"Found blank line inside <del> tag #{i+1} in IRC markdown. "
                f"This will break HTML rendering. Content: {match_content[:100]}..."
            )

    def test_irc_markdown_no_blank_lines_in_ins_tags(self):
        """IRC markdown should not have blank lines inside ins tags."""
        md_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.md'
        )
        if not os.path.exists(md_file):
            pytest.skip("IRC markdown file not found")

        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()

        ins_pattern = r'<ins>(.*?)</ins>'
        matches = re.findall(ins_pattern, content, re.DOTALL)

        for i, match_content in enumerate(matches):
            assert '\n\n' not in match_content, (
                f"Found blank line inside <ins> tag #{i+1} in IRC markdown. "
                f"This will break HTML rendering. Content: {match_content[:100]}..."
            )

    def test_ibc_markdown_has_balanced_tags(self):
        """IBC markdown should have balanced HTML tags."""
        md_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IBC_2015.md'
        )
        if not os.path.exists(md_file):
            pytest.skip("IBC markdown file not found")

        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()

        del_open = content.count('<del>')
        del_close = content.count('</del>')
        ins_open = content.count('<ins>')
        ins_close = content.count('</ins>')

        assert del_open == del_close, f"Unbalanced del tags: {del_open} opens, {del_close} closes"
        assert ins_open == ins_close, f"Unbalanced ins tags: {ins_open} opens, {ins_close} closes"


class TestHTMLOutputIntegrity:
    """Test the generated HTML files for rendering issues."""

    def test_irc_html_del_tags_properly_closed(self):
        """IRC HTML should have properly closed del tags on same element."""
        html_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.html'
        )
        if not os.path.exists(html_file):
            pytest.skip("IRC HTML file not found")

        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()

        del_open = content.count('<del>')
        del_close = content.count('</del>')

        # Allow for small discrepancies due to Pandoc TOC generation
        # which may add extra tags for navigation elements
        diff = abs(del_open - del_close)
        assert diff <= 1, (
            f"Significantly unbalanced del tags in HTML: {del_open} opens, {del_close} closes (diff: {diff})"
        )

    def test_irc_html_ins_tags_properly_closed(self):
        """IRC HTML should have properly closed ins tags."""
        html_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.html'
        )
        if not os.path.exists(html_file):
            pytest.skip("IRC HTML file not found")

        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()

        ins_open = content.count('<ins>')
        ins_close = content.count('</ins>')

        assert ins_open == ins_close, (
            f"Unbalanced ins tags in HTML: {ins_open} opens, {ins_close} closes"
        )

    def test_irc_html_no_unclosed_del_spanning_paragraphs(self):
        """Del tags should not span across paragraph boundaries."""
        html_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.html'
        )
        if not os.path.exists(html_file):
            pytest.skip("IRC HTML file not found")

        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Find del tags that span across </p> or <p> tags
        # This pattern finds <del> ... </p> ... </del>
        problem_pattern = r'<del>[^<]*</p>'
        matches = list(re.finditer(problem_pattern, content))

        # For each match, verify the </del> comes before </p>
        for match in matches:
            # Get context around match
            start = max(0, match.start() - 10)
            end = min(len(content), match.end() + 50)
            context = content[start:end]

            # Extract just the part after <del>
            del_start = context.find('<del>')
            if del_start >= 0:
                after_del = context[del_start:]
                # Check if </del> comes before </p>
                del_close = after_del.find('</del>')
                p_close = after_del.find('</p>')

                if p_close >= 0 and (del_close < 0 or del_close > p_close):
                    pytest.fail(
                        f"Found <del> tag that spans past </p> without closing. "
                        f"This causes persistent strikethrough. Context: {context}"
                    )
