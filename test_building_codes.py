#!/usr/bin/env python3
"""
Unit tests for the building codes project.

Tests all major components:
- PDF extraction
- Amendment parsing
- Document building
- Cross-reference generation
- Data validation
"""

import unittest
import json
import os
import tempfile
from pathlib import Path


class TestPDFExtraction(unittest.TestCase):
    """Test PDF text extraction functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = Path(__file__).parent

    def test_cochise_amendments_extracted(self):
        """Test that Cochise amendments PDF was extracted."""
        amendments_file = self.test_dir / 'cochise-local-amendments.txt'
        self.assertTrue(amendments_file.exists(), "Amendments text file should exist")

        with open(amendments_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Should have extracted 19 pages
        self.assertIn('PAGE 1', content)
        self.assertIn('PAGE 19', content)

        # Should contain key amendment text
        self.assertIn('INTERNATIONAL BUILDING CODE', content)
        self.assertIn('INTERNATIONAL RESIDENTIAL CODE', content)
        self.assertIn('2015 EDITION', content)

    def test_amendments_character_count(self):
        """Test that amendments extraction has reasonable content."""
        amendments_file = self.test_dir / 'cochise-local-amendments.txt'

        with open(amendments_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Should be around 38,950 characters
        self.assertGreater(len(content), 35000, "Should have substantial content")
        self.assertLess(len(content), 45000, "Should not have excessive content")


class TestAmendmentParsing(unittest.TestCase):
    """Test amendment parsing logic."""

    def setUp(self):
        """Load parsed amendments."""
        self.test_dir = Path(__file__).parent
        amendments_file = self.test_dir / 'parsed_amendments.json'

        with open(amendments_file, 'r', encoding='utf-8') as f:
            self.amendments = json.load(f)

    def test_all_codes_present(self):
        """Test that all expected codes are in the parsed data."""
        expected_codes = ['IBC', 'IRC', 'IPC', 'IMC', 'NEC', 'IEBC', 'IFC', 'IECC', 'IFGC', 'ISPSC', 'TINY']

        for code in expected_codes:
            self.assertIn(code, self.amendments, f"{code} should be in amendments")
            self.assertIn('name', self.amendments[code], f"{code} should have a name")
            self.assertIn('amendments', self.amendments[code], f"{code} should have amendments list")

    def test_ibc_amendments_structure(self):
        """Test IBC amendments have proper structure."""
        ibc_amendments = self.amendments['IBC']['amendments']

        self.assertIsInstance(ibc_amendments, list, "IBC amendments should be a list")
        self.assertGreater(len(ibc_amendments), 0, "Should have IBC amendments")

        # Check first amendment structure
        if ibc_amendments:
            first_amend = ibc_amendments[0]
            self.assertIn('number', first_amend, "Amendment should have number")
            self.assertIn('section', first_amend, "Amendment should have section")
            self.assertIn('text', first_amend, "Amendment should have text")
            self.assertIn('page', first_amend, "Amendment should have page")

    def test_irc_amendments_count(self):
        """Test IRC has reasonable number of amendments."""
        irc_amendments = self.amendments['IRC']['amendments']

        # IRC should have around 18-20 amendments
        self.assertGreater(len(irc_amendments), 15, "IRC should have multiple amendments")
        self.assertLess(len(irc_amendments), 25, "IRC amendment count should be reasonable")

    def test_section_references_format(self):
        """Test that section references are properly formatted."""
        ibc_amendments = self.amendments['IBC']['amendments']

        for amend in ibc_amendments:
            section = amend.get('section', '')
            # Section should not be empty and should not have "Section " prefix
            self.assertTrue(section, "Section reference should not be empty")
            self.assertNotIn('Section ', section, "Section ref should not include 'Section ' prefix")


class TestIBCExtraction(unittest.TestCase):
    """Test IBC chapter extraction."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = Path(__file__).parent
        self.chapters_dir = self.test_dir / 'ibc_chapters'

    def test_all_chapters_extracted(self):
        """Test that all 35 chapters were extracted."""
        self.assertTrue(self.chapters_dir.exists(), "Chapters directory should exist")

        chapter_files = list(self.chapters_dir.glob('chapter_*.txt'))
        self.assertEqual(len(chapter_files), 35, "Should have exactly 35 chapter files")

    def test_chapter_files_have_content(self):
        """Test that chapter files contain actual content."""
        for i in range(1, 36):
            chapter_file = self.chapters_dir / f'chapter_{i:02d}.txt'
            self.assertTrue(chapter_file.exists(), f"Chapter {i} should exist")

            with open(chapter_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Each chapter should have substantial content
            # (except chapter 34 which is reserved)
            if i != 34:
                self.assertGreater(len(content), 300, f"Chapter {i} should have content")

    def test_chapter_headers(self):
        """Test that chapters have proper headers."""
        chapter_file = self.chapters_dir / 'chapter_01.txt'

        with open(chapter_file, 'r', encoding='utf-8') as f:
            content = f.read()

        self.assertIn('CHAPTER 1', content, "Should have chapter number")
        self.assertIn('SCOPE AND ADMINISTRATION', content.upper(), "Should have chapter title")

    def test_extraction_progress_log(self):
        """Test that extraction progress was logged."""
        progress_file = self.test_dir / 'extraction_progress.json'
        self.assertTrue(progress_file.exists(), "Progress log should exist")

        with open(progress_file, 'r', encoding='utf-8') as f:
            progress = json.load(f)

        self.assertEqual(len(progress), 35, "Should have 35 extraction records")

        # All should be successful
        for record in progress:
            self.assertTrue(record.get('success'), f"Chapter {record['chapter']} should be successful")


class TestDocumentBuilding(unittest.TestCase):
    """Test combined document building."""

    def setUp(self):
        """Load combined document."""
        self.test_dir = Path(__file__).parent
        self.doc_file = self.test_dir / 'Cochise_County_Building_Code_2015_IBC.md'

        with open(self.doc_file, 'r', encoding='utf-8') as f:
            self.content = f.read()

    def test_document_exists(self):
        """Test that combined document was created."""
        self.assertTrue(self.doc_file.exists(), "Combined document should exist")

    def test_document_size(self):
        """Test document has reasonable size."""
        size = len(self.content)

        # Should be around 2.5-2.6 million characters
        self.assertGreater(size, 2_000_000, "Document should have substantial content")
        self.assertLess(size, 3_000_000, "Document size should be reasonable")

    def test_cover_page_present(self):
        """Test that cover page is included."""
        self.assertIn('COCHISE COUNTY, ARIZONA', self.content)
        self.assertIn('BUILDING CODE REFERENCE DOCUMENT', self.content)
        self.assertIn('IMPORTANT DISCLAIMERS', self.content)
        self.assertIn('Resolution 21-15', self.content)

    def test_base_code_markers(self):
        """Test that [BASE CODE] markers are present."""
        base_code_count = self.content.count('[BASE CODE]')

        # Should have marker for each of 35 chapters, plus one in the legend
        self.assertGreaterEqual(base_code_count, 35, "Should have BASE CODE markers for chapters")

    def test_climatic_data_present(self):
        """Test that Cochise County climatic data is included."""
        self.assertIn('115 mph', self.content, "Should include wind speed")
        self.assertIn('Seismic Design Category', self.content)
        self.assertIn('Very Heavy', self.content, "Should include termite rating")
        self.assertIn('3 inches per hour', self.content, "Should include rainfall")

    def test_amendments_section_present(self):
        """Test that comprehensive amendments section exists."""
        self.assertIn('COMPREHENSIVE COCHISE COUNTY AMENDMENTS', self.content)
        self.assertIn('[COCHISE COUNTY AMENDMENT]', self.content)

    def test_cross_reference_present(self):
        """Test that cross-reference index is included."""
        self.assertIn('CROSS-REFERENCE INDEX', self.content)
        self.assertIn('IBC Sections Modified', self.content)
        self.assertIn('Quick Reference', self.content)

    def test_contact_information(self):
        """Test that county contact info is included."""
        self.assertIn('1415 Melody Lane', self.content)
        self.assertIn('520-432-9300', self.content)
        self.assertIn('developmentservices@cochise.az.gov', self.content)

    def test_no_emojis_in_main_document(self):
        """Test that emojis were removed from the document."""
        # Common emojis that might appear
        emojis = ['⚠️', '🚰', '⚡', '🏗️', '🔥', '🏊']

        for emoji in emojis:
            self.assertNotIn(emoji, self.content, f"Document should not contain emoji: {emoji}")


class TestCrossReference(unittest.TestCase):
    """Test cross-reference index generation."""

    def setUp(self):
        """Load cross-reference index."""
        self.test_dir = Path(__file__).parent
        self.index_file = self.test_dir / 'Cross_Reference_Index.md'

        with open(self.index_file, 'r', encoding='utf-8') as f:
            self.content = f.read()

    def test_index_exists(self):
        """Test that index file was created."""
        self.assertTrue(self.index_file.exists(), "Cross-reference index should exist")

    def test_ibc_amendments_listed(self):
        """Test that IBC amendments are listed."""
        self.assertIn('International Building Code (IBC) Amendments', self.content)
        self.assertIn('Section', self.content)

    def test_quick_reference_present(self):
        """Test that quick reference guide is included."""
        self.assertIn('Quick Reference: Most Common Amendments', self.content)
        self.assertIn('Water Conservation', self.content)
        self.assertIn('Electrical', self.content)
        self.assertIn('Structural', self.content)


class TestPDFGeneration(unittest.TestCase):
    """Test PDF generation."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = Path(__file__).parent
        self.pdf_file = self.test_dir / 'Cochise_County_Building_Code_2015_IBC.pdf'

    def test_pdf_exists(self):
        """Test that PDF was generated."""
        self.assertTrue(self.pdf_file.exists(), "PDF should exist")

    def test_pdf_size(self):
        """Test PDF has reasonable size."""
        size = self.pdf_file.stat().st_size

        # Should be around 2-3 MB
        self.assertGreater(size, 1_500_000, "PDF should be at least 1.5 MB")
        self.assertLess(size, 4_000_000, "PDF should not exceed 4 MB")

    def test_pdf_is_valid(self):
        """Test that PDF file has valid header."""
        with open(self.pdf_file, 'rb') as f:
            header = f.read(8)

        self.assertTrue(header.startswith(b'%PDF'), "Should have valid PDF header")


class TestDataIntegrity(unittest.TestCase):
    """Test data integrity and consistency."""

    def setUp(self):
        """Load all data files."""
        self.test_dir = Path(__file__).parent

        with open(self.test_dir / 'parsed_amendments.json', 'r') as f:
            self.amendments = json.load(f)

        with open(self.test_dir / 'extraction_progress.json', 'r') as f:
            self.extraction = json.load(f)

    def test_no_duplicate_chapter_extractions(self):
        """Test that each chapter was only extracted once."""
        chapter_nums = [rec['chapter'] for rec in self.extraction]

        # Should have unique chapter numbers
        self.assertEqual(len(chapter_nums), len(set(chapter_nums)),
                        "Should not have duplicate chapters")

    def test_all_chapters_sequential(self):
        """Test that chapters 1-35 are all present."""
        chapter_nums = sorted([rec['chapter'] for rec in self.extraction])

        self.assertEqual(chapter_nums, list(range(1, 36)),
                        "Should have chapters 1-35 in sequence")

    def test_amendment_pages_valid(self):
        """Test that amendment page references are valid."""
        for code_key, code_data in self.amendments.items():
            for amend in code_data.get('amendments', []):
                page = amend.get('page')
                self.assertIsInstance(page, int, f"Page should be integer for {code_key}")
                self.assertGreater(page, 0, "Page should be positive")
                self.assertLess(page, 25, "Page should be reasonable")


class TestKeyAmendments(unittest.TestCase):
    """Test that key amendments are properly captured."""

    def setUp(self):
        """Load amendments."""
        self.test_dir = Path(__file__).parent

        with open(self.test_dir / 'cochise-local-amendments.txt', 'r') as f:
            self.amendments_text = f.read()

    def test_water_conservation_amendments(self):
        """Test that water conservation amendments are captured."""
        self.assertIn('waterless', self.amendments_text.lower())
        self.assertIn('3 gallons per minute', self.amendments_text.lower())
        self.assertIn('1.6 gallons per flush', self.amendments_text.lower())

    def test_electrical_amendments(self):
        """Test that electrical amendments are captured."""
        self.assertIn('200 amperes', self.amendments_text)
        self.assertIn('surface-mounted', self.amendments_text.lower())
        self.assertIn('smoke alarms', self.amendments_text.lower())

    def test_structural_amendments(self):
        """Test that structural amendments are captured."""
        self.assertIn('12 inches', self.amendments_text)
        self.assertIn('18 inches', self.amendments_text)
        self.assertIn('masonry', self.amendments_text.lower())

    def test_fire_protection_amendments(self):
        """Test that fire protection amendments are captured."""
        self.assertIn('sprinkler', self.amendments_text.lower())
        self.assertIn('two stories', self.amendments_text.lower())

    def test_pool_amendments(self):
        """Test that swimming pool amendments are captured."""
        self.assertIn('24 inches', self.amendments_text)
        self.assertIn('60 inches', self.amendments_text)


def run_tests():
    """Run all tests and generate report."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestPDFExtraction))
    suite.addTests(loader.loadTestsFromTestCase(TestAmendmentParsing))
    suite.addTests(loader.loadTestsFromTestCase(TestIBCExtraction))
    suite.addTests(loader.loadTestsFromTestCase(TestDocumentBuilding))
    suite.addTests(loader.loadTestsFromTestCase(TestCrossReference))
    suite.addTests(loader.loadTestsFromTestCase(TestPDFGeneration))
    suite.addTests(loader.loadTestsFromTestCase(TestDataIntegrity))
    suite.addTests(loader.loadTestsFromTestCase(TestKeyAmendments))

    # Run with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Print summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")

    if result.wasSuccessful():
        print("\n✓ ALL TESTS PASSED!")
    else:
        print("\n✗ SOME TESTS FAILED")

    return result


if __name__ == '__main__':
    run_tests()
