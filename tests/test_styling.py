#!/usr/bin/env python3
"""Tests for PDF styling and CSS generation."""

import sys
import os
import pytest

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from generate_professional_pdf import generate_css_with_headers, CODE_CONFIGS


class TestCSSGeneration:
    """Test CSS generation for professional PDF styling."""

    def test_css_uses_sans_serif_font(self):
        """CSS should use Arial/Helvetica sans-serif fonts."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert 'font-family: Arial, Helvetica, sans-serif;' in css

    def test_css_has_light_gray_headers(self):
        """Page headers should be light gray (#888)."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert 'color: #888;' in css

    def test_css_has_blue_links(self):
        """Links should be blue (#2563eb)."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert 'color: #2563eb;' in css
        assert '#TOC a' in css

    def test_css_has_bullet_hierarchy(self):
        """TOC should have proper bullet hierarchy (disc, circle, square)."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert 'list-style-type: disc;' in css
        assert 'list-style-type: circle;' in css
        assert 'list-style-type: square;' in css

    def test_css_has_centered_page_numbers(self):
        """Page numbers should be centered at bottom."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert '@bottom-center' in css
        assert 'counter(page)' in css

    def test_css_includes_amendment_formatting(self):
        """CSS should include styling for del (strikethrough) and ins (underline) tags."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert 'del {' in css
        assert 'text-decoration: line-through;' in css
        assert 'ins {' in css
        assert 'text-decoration: underline;' in css

    def test_css_has_proper_margins(self):
        """Page should have 1-inch margins."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert 'margin: 1in 1in 1in 1in;' in css

    def test_ibc_config_has_correct_headers(self):
        """IBC config should have correct header content."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert 'COCHISE COUNTY BUILDING CODE' in css
        assert 'Cochise County Building Code' in css
        assert '2015 IBC with Local Amendments' in css

    def test_irc_config_has_correct_headers(self):
        """IRC config should have correct header content."""
        config = CODE_CONFIGS['IRC']
        css = generate_css_with_headers(config)
        assert 'COCHISE COUNTY RESIDENTIAL CODE' in css
        assert 'Cochise County Residential Code' in css
        assert '2015 IRC with Local Amendments' in css

    def test_all_code_configs_exist(self):
        """All expected code types should have configurations."""
        expected_codes = ['IBC', 'IRC', 'IPC', 'IMC', 'IFC', 'IFGC']
        for code in expected_codes:
            assert code in CODE_CONFIGS
            assert 'input_md' in CODE_CONFIGS[code]
            assert 'output_html' in CODE_CONFIGS[code]
            assert 'output_pdf' in CODE_CONFIGS[code]
            assert 'title' in CODE_CONFIGS[code]
            assert 'header_left' in CODE_CONFIGS[code]
            assert 'footer_left' in CODE_CONFIGS[code]

    def test_css_has_toc_page_break(self):
        """TOC should have page break after it."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert '#TOC {' in css
        assert 'page-break-after: always;' in css

    def test_css_has_table_styling(self):
        """Tables should have proper styling."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert 'border-collapse: collapse;' in css
        assert 'page-break-inside: avoid;' in css

    def test_css_prevents_orphans_and_widows(self):
        """Paragraphs should prevent orphans and widows."""
        config = CODE_CONFIGS['IBC']
        css = generate_css_with_headers(config)
        assert 'orphans: 3;' in css
        assert 'widows: 3;' in css


class TestHTMLOutput:
    """Test that generated HTML files have correct styling."""

    def test_ibc_html_exists_and_has_toc(self):
        """IBC HTML should exist and contain TOC."""
        html_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IBC_2015.html'
        )
        if os.path.exists(html_file):
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            # Check for TOC markers
            assert 'id="TOC"' in content or 'class="toc"' in content or 'Table of Contents' in content

    def test_irc_html_exists_and_has_toc(self):
        """IRC HTML should exist and contain TOC."""
        html_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.html'
        )
        if os.path.exists(html_file):
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            # Check for TOC markers
            assert 'id="TOC"' in content or 'class="toc"' in content or 'Table of Contents' in content

    def test_ibc_html_uses_arial_font(self):
        """IBC HTML should specify Arial font family."""
        html_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IBC_2015.html'
        )
        if os.path.exists(html_file):
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            assert 'Arial' in content or 'sans-serif' in content

    def test_irc_html_uses_arial_font(self):
        """IRC HTML should specify Arial font family."""
        html_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IRC_2015.html'
        )
        if os.path.exists(html_file):
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            assert 'Arial' in content or 'sans-serif' in content

    def test_ibc_html_has_blue_links(self):
        """IBC HTML should have blue link color defined."""
        html_file = os.path.join(
            os.path.dirname(__file__), '..', 'output', 'Cochise_County_IBC_2015.html'
        )
        if os.path.exists(html_file):
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            # Check for blue color in CSS
            assert '#2563eb' in content or 'blue' in content.lower()
