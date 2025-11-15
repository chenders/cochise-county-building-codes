#!/usr/bin/env python3
"""Extract text from PDF files."""

import sys

try:
    from pypdf import PdfReader
except ImportError:
    try:
        from PyPDF2 import PdfReader
    except ImportError:
        print("Error: Neither pypdf nor PyPDF2 is installed.")
        print("Please install one: pip install pypdf")
        sys.exit(1)

def extract_text_from_pdf(pdf_path, output_path):
    """Extract text from PDF and save to text file."""
    try:
        reader = PdfReader(pdf_path)
        text_content = []

        print(f"Processing {pdf_path}...")
        print(f"Total pages: {len(reader.pages)}")

        for i, page in enumerate(reader.pages, 1):
            print(f"Extracting page {i}...", end='\r')
            text = page.extract_text()
            text_content.append(f"\n{'='*80}\nPAGE {i}\n{'='*80}\n\n{text}")

        full_text = "\n".join(text_content)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(full_text)

        print(f"\n✓ Extracted {len(reader.pages)} pages to {output_path}")
        print(f"✓ Total characters: {len(full_text)}")

    except Exception as e:
        print(f"Error processing {pdf_path}: {e}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python extract_pdf.py <input.pdf> <output.txt>")
        sys.exit(1)

    extract_text_from_pdf(sys.argv[1], sys.argv[2])
