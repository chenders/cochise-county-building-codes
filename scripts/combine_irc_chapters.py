#!/usr/bin/env python3
"""Combine IRC chapters into a professional markdown document."""

from pathlib import Path
import sys

# Add parent dir to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from extraction_utils import combine_chapters_to_markdown, create_professional_template


def main():
    """Create professional IRC markdown from extracted chapters."""

    # Paths
    base_dir = Path(__file__).parent.parent
    chapter_dir = Path(__file__).parent / 'irc_chapters'
    output_file = base_dir / 'src' / 'markdown' / 'Cochise_County_Building_Code_2015_IRC_Professional.md'

    # Create output directory if needed
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # Create IRC-specific front matter
    front_matter = create_professional_template(
        code_name='IRC',
        code_full_name='International Residential Code',
        edition_year='2015',
        county_name='Cochise County',
        resolution_number='21-15',
        effective_date='August 26, 2021'
    )

    # Combine chapters
    combine_chapters_to_markdown(
        chapter_files_dir=str(chapter_dir),
        output_file=str(output_file),
        code_title='International Residential Code 2015',
        front_matter=front_matter
    )

    # Report size
    size = output_file.stat().st_size
    print(f"\nFinal document size: {size:,} bytes ({size/1024/1024:.2f} MB)")


if __name__ == '__main__':
    main()
