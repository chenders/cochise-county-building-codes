#!/usr/bin/env python3
"""Clean markdown file for XeLaTeX compilation by removing LaTeX-specific markup."""

import re

def clean_latex_blocks(content):
    """Remove LaTeX-specific code blocks."""
    # Remove ```{=latex} blocks (complete blocks)
    content = re.sub(
        r'```\{=latex\}.*?```',
        '',
        content,
        flags=re.DOTALL | re.MULTILINE
    )

    # Remove orphaned {=latex} lines
    content = re.sub(r'^\{=latex\}\s*$', '', content, flags=re.MULTILINE)

    # Remove lines with just --- followed by {=latex}
    content = re.sub(r'^---\s*\n\{=latex\}\s*\n', '', content, flags=re.MULTILINE)

    # Remove standalone LaTeX commands at start of lines
    content = re.sub(r'^\\[a-zA-Z]+.*$', '', content, flags=re.MULTILINE)

    # Clean up multiple blank lines
    content = re.sub(r'\n{3,}', '\n\n', content)

    return content

def main():
    input_file = 'Cochise_County_Building_Code_2015_IBC_Professional.md'

    print(f"Reading {input_file}...")
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    print("Removing LaTeX-specific markup...")
    cleaned = clean_latex_blocks(content)

    print(f"Writing cleaned file...")
    with open(input_file, 'w', encoding='utf-8') as f:
        f.write(cleaned)

    print("✓ Cleaned for XeLaTeX compilation")

    # Show statistics
    latex_blocks_removed = content.count('```{=latex}')
    print(f"\nRemoved {latex_blocks_removed} LaTeX code blocks")

if __name__ == '__main__':
    main()
