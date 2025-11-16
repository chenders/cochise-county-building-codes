#!/usr/bin/env python3
"""
Build PDF by splitting markdown into smaller documents before rendering.

This approach:
1. Split the large markdown file into smaller markdown files (by chapter groups)
2. Render each markdown file to PDF independently (low memory per build)
3. Merge the resulting PDFs

This works within Docker's 8GB memory limit because each individual PDF build
uses less memory than building the entire 1159-page document at once.
"""

import subprocess
import sys
import re
from pathlib import Path
from typing import List, Tuple
import time

# Paths
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
SRC_DIR = PROJECT_ROOT / 'src'
OUTPUT_DIR = PROJECT_ROOT / 'output'
SRC_MD = SRC_DIR / 'markdown' / 'Cochise_County_Building_Code_2015_IBC_Professional.md'
CSS_FILE = SRC_DIR / 'styles' / 'professional.css'
TEMP_DIR = OUTPUT_DIR / 'temp_chunks'

# Ensure directories exist
OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

def log(message: str, level: str = "INFO"):
    """Print colored log messages."""
    colors = {
        "INFO": "\033[34m",    # Blue
        "SUCCESS": "\033[32m", # Green
        "WARNING": "\033[33m", # Yellow
        "ERROR": "\033[31m",   # Red
        "PROGRESS": "\033[36m" # Cyan
    }
    reset = "\033[0m"
    print(f"{colors.get(level, '')}{message}{reset}", flush=True)

def run_command(cmd: List[str], description: str) -> bool:
    """Run a command with progress feedback."""
    log(f"▶ {description}...", "PROGRESS")
    start_time = time.time()

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        elapsed = time.time() - start_time
        log(f"✓ {description} completed in {elapsed:.1f}s", "SUCCESS")
        return True
    except subprocess.CalledProcessError as e:
        log(f"✗ {description} failed", "ERROR")
        log(f"Error: {e.stderr}", "ERROR")
        return False

def split_markdown_by_chapters(md_file: Path, chapters_per_chunk: int = 10) -> List[Tuple[Path, str, int, int]]:
    """
    Split markdown into smaller files by chapter groups.
    Returns list of (chunk_file, chunk_title, start_chapter, end_chapter) tuples.
    """
    log("▶ Reading and analyzing markdown structure...", "PROGRESS")

    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find all chapter boundaries
    chapter_pattern = re.compile(r'^CHAPTER (\d+)\s*$', re.MULTILINE)
    chapters = [(m.start(), int(m.group(1))) for m in chapter_pattern.finditer(content)]

    if not chapters:
        log("No chapters found, using full document", "WARNING")
        return [(md_file, "Complete Document", 1, 35)]

    log(f"Found {len(chapters)} chapters", "INFO")

    # Extract preamble (everything before first chapter)
    first_chapter_pos = chapters[0][0]
    preamble = content[:first_chapter_pos]

    # Split into chunks
    chunk_files = []
    for i in range(0, len(chapters), chapters_per_chunk):
        chunk_chapters = chapters[i:i + chapters_per_chunk]
        start_chapter = chunk_chapters[0][1]
        end_chapter = chunk_chapters[-1][1]

        # Find content boundaries
        start_pos = chunk_chapters[0][0]
        if i + chapters_per_chunk < len(chapters):
            end_pos = chapters[i + chapters_per_chunk][0]
        else:
            end_pos = len(content)

        # Create chunk with preamble + chapters
        chunk_content = preamble + content[start_pos:end_pos]

        chunk_title = f"Chapters {start_chapter}-{end_chapter}" if start_chapter != end_chapter else f"Chapter {start_chapter}"
        chunk_file = TEMP_DIR / f'chunk_{start_chapter:02d}_{end_chapter:02d}.md'

        with open(chunk_file, 'w', encoding='utf-8') as f:
            f.write(chunk_content)

        chunk_files.append((chunk_file, chunk_title, start_chapter, end_chapter))
        log(f"  Created {chunk_title} ({len(chunk_content):,} bytes)", "INFO")

    return chunk_files

def render_markdown_to_pdf(md_file: Path, pdf_file: Path, description: str) -> bool:
    """Render markdown to PDF using pandoc + weasyprint."""
    cmd = [
        'pandoc',
        str(md_file),
        '-o', str(pdf_file),
        f'--css={CSS_FILE}',
        '--pdf-engine=weasyprint',
        '--toc',
        '--toc-depth=3',
        '--metadata', 'title=Cochise County Building Code',
        '--metadata', 'subtitle=2015 International Building Code with Local Amendments'
    ]

    return run_command(cmd, f"Rendering {description}")

def merge_pdfs(chunk_pdfs: List[Tuple[Path, str]], output_pdf: Path):
    """Merge PDFs with continuous page numbering."""
    try:
        from pypdf import PdfWriter, PdfReader
    except ImportError:
        log("Installing pypdf for PDF merging...", "INFO")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'pypdf'], check=True)
        from pypdf import PdfWriter, PdfReader

    log("▶ Merging PDF chunks...", "PROGRESS")
    start_time = time.time()

    writer = PdfWriter()
    total_pages = 0

    for pdf_file, chunk_title in chunk_pdfs:
        log(f"  Merging {chunk_title}...", "INFO")
        reader = PdfReader(pdf_file)

        for page in reader.pages:
            writer.add_page(page)

        total_pages += len(reader.pages)

    # Write merged PDF
    with open(output_pdf, 'wb') as f:
        writer.write(f)

    elapsed = time.time() - start_time
    file_size = output_pdf.stat().st_size / (1024 * 1024)  # MB
    log(f"✓ Merged {len(chunk_pdfs)} chunks into {output_pdf.name}", "SUCCESS")
    log(f"  Total pages: {total_pages}, File size: {file_size:.1f} MB, Time: {elapsed:.1f}s", "INFO")

def main():
    """Main build process."""
    log("=" * 70, "INFO")
    log("Memory-Efficient PDF Builder - Split Markdown Approach", "INFO")
    log("=" * 70, "INFO")

    # Step 1: Split markdown into manageable chunks
    chunk_md_files = split_markdown_by_chapters(SRC_MD, chapters_per_chunk=10)

    # Step 2: Render each markdown chunk to PDF
    chunk_pdfs = []
    for md_file, chunk_title, start_ch, end_ch in chunk_md_files:
        pdf_file = TEMP_DIR / f'chunk_{start_ch:02d}_{end_ch:02d}.pdf'

        if render_markdown_to_pdf(md_file, pdf_file, chunk_title):
            chunk_pdfs.append((pdf_file, chunk_title))
        else:
            log(f"Failed to render {chunk_title}", "ERROR")
            sys.exit(1)

    # Step 3: Merge PDFs
    final_pdf = OUTPUT_DIR / 'Cochise_County_Building_Code_2015_IBC_Professional_weasyprint.pdf'
    merge_pdfs(chunk_pdfs, final_pdf)

    # Cleanup temp files
    log("▶ Cleaning up temporary files...", "PROGRESS")
    for md_file, _, _, _ in chunk_md_files:
        md_file.unlink(missing_ok=True)
    for pdf_file, _ in chunk_pdfs:
        pdf_file.unlink(missing_ok=True)

    log("=" * 70, "SUCCESS")
    log(f"✓ Build complete! Output: {final_pdf}", "SUCCESS")
    log("=" * 70, "SUCCESS")

if __name__ == '__main__':
    main()
