#!/usr/bin/env python3
"""
Generate professional PDF documents for building codes using Pandoc and WeasyPrint.

This script creates HTML with Table of Contents from markdown, then converts to PDF
using WeasyPrint with professional styling matching the IBC output format.

Usage:
    python generate_professional_pdf.py IRC
    python generate_professional_pdf.py IBC
    python generate_professional_pdf.py IPC
"""

import sys
import subprocess
from pathlib import Path
import tempfile

# Document-specific configuration
# Standardized naming: Cochise_County_{CODE}_2015.{ext}
CODE_CONFIGS = {
    'IBC': {
        'input_md': 'output/Cochise_County_IBC_2015_Amended_Complete.md',
        'output_html': 'output/Cochise_County_IBC_2015_Professional.html',
        'output_pdf': 'output/Cochise_County_IBC_2015_Professional.pdf',
        'title': 'Cochise County Building Code',
        'subtitle': '2015 International Building Code with Local Amendments',
        'header_left': 'COCHISE COUNTY BUILDING CODE',
        'header_right': '2015 IBC',
        'footer_left': '2015 IBC with Local Amendments',
    },
    'IRC': {
        'input_md': 'output/Cochise_County_IRC_2015_Amended_Complete.md',
        'output_html': 'output/Cochise_County_IRC_2015_Professional.html',
        'output_pdf': 'output/Cochise_County_IRC_2015_Professional.pdf',
        'title': 'Cochise County Residential Code',
        'subtitle': '2015 International Residential Code with Local Amendments',
        'header_left': 'COCHISE COUNTY RESIDENTIAL CODE',
        'header_right': '2015 IRC',
        'footer_left': '2015 IRC with Local Amendments',
    },
    'IPC': {
        'input_md': 'output/Cochise_County_IPC_2015.md',
        'output_html': 'output/Cochise_County_IPC_2015.html',
        'output_pdf': 'output/Cochise_County_IPC_2015.pdf',
        'title': 'Cochise County Plumbing Code',
        'subtitle': '2015 International Plumbing Code with Local Amendments',
        'header_left': 'COCHISE COUNTY PLUMBING CODE',
        'header_right': '2015 IPC',
        'footer_left': '2015 IPC with Local Amendments',
    },
    'IMC': {
        'input_md': 'output/Cochise_County_IMC_2015.md',
        'output_html': 'output/Cochise_County_IMC_2015.html',
        'output_pdf': 'output/Cochise_County_IMC_2015.pdf',
        'title': 'Cochise County Mechanical Code',
        'subtitle': '2015 International Mechanical Code with Local Amendments',
        'header_left': 'COCHISE COUNTY MECHANICAL CODE',
        'header_right': '2015 IMC',
        'footer_left': '2015 IMC with Local Amendments',
    },
    'IFC': {
        'input_md': 'output/Cochise_County_IFC_2015.md',
        'output_html': 'output/Cochise_County_IFC_2015.html',
        'output_pdf': 'output/Cochise_County_IFC_2015.pdf',
        'title': 'Cochise County Fire Code',
        'subtitle': '2015 International Fire Code with Local Amendments',
        'header_left': 'COCHISE COUNTY FIRE CODE',
        'header_right': '2015 IFC',
        'footer_left': '2015 IFC with Local Amendments',
    },
    'IFGC': {
        'input_md': 'output/Cochise_County_IFGC_2015.md',
        'output_html': 'output/Cochise_County_IFGC_2015.html',
        'output_pdf': 'output/Cochise_County_IFGC_2015.pdf',
        'title': 'Cochise County Fuel Gas Code',
        'subtitle': '2015 International Fuel Gas Code with Local Amendments',
        'header_left': 'COCHISE COUNTY FUEL GAS CODE',
        'header_right': '2015 IFGC',
        'footer_left': '2015 IFGC with Local Amendments',
    },
}


def generate_css_with_headers(config: dict) -> str:
    """Generate CSS with document-specific headers and footers."""
    return f'''/* WeasyPrint-Compatible Professional Building Code Styling */
/* Document: {config['title']} */
/* Style based on clean, modern legal document format */

/* Page setup */
@page {{
  size: letter;
  margin: 1in 1in 1in 1in;

  @top-left {{
    content: "{config['header_left']}";
    font-size: 9pt;
    font-family: Arial, Helvetica, sans-serif;
    color: #888;
  }}

  @top-right {{
    content: "{config['title']} - {config['footer_left']}";
    font-size: 9pt;
    font-family: Arial, Helvetica, sans-serif;
    color: #888;
  }}

  @bottom-center {{
    content: counter(page);
    font-size: 9pt;
    font-family: Arial, Helvetica, sans-serif;
    color: #888;
  }}
}}

/* Typography - Clean sans-serif */
body {{
  font-family: Arial, Helvetica, sans-serif;
  font-size: 11pt;
  line-height: 1.5;
  color: #000;
  text-align: left;
}}

/* Headers - Bold, black, clean */
h1 {{
  font-size: 18pt;
  font-weight: bold;
  margin-top: 30pt;
  margin-bottom: 20pt;
  page-break-before: always;
  text-transform: uppercase;
  color: #000;
}}

h1:first-of-type {{
  page-break-before: avoid;
}}

h2 {{
  font-size: 14pt;
  font-weight: bold;
  margin-top: 20pt;
  margin-bottom: 10pt;
  color: #000;
}}

h3 {{
  font-size: 12pt;
  font-weight: bold;
  margin-top: 15pt;
  margin-bottom: 8pt;
  color: #000;
}}

h4 {{
  font-size: 11pt;
  font-weight: bold;
  margin-top: 12pt;
  margin-bottom: 6pt;
  color: #000;
}}

/* Paragraphs */
p {{
  margin-bottom: 8pt;
  text-align: left;
  orphans: 3;
  widows: 3;
}}

/* Amendment inline formatting - strikethrough and insertion */
del {{
  text-decoration: line-through;
  color: #990000;
  background-color: #ffe0e0;
  padding: 0 2pt;
}}

ins {{
  text-decoration: underline;
  color: #006600;
  background-color: #e0ffe0;
  padding: 0 2pt;
}}

/* Tables */
table {{
  width: 100%;
  border-collapse: collapse;
  margin: 15pt 0;
  page-break-inside: avoid;
  font-size: 10pt;
}}

thead {{
  background-color: #f0f0f0;
  font-weight: bold;
}}

th {{
  padding: 6pt;
  text-align: left;
  border: 1pt solid #ccc;
  background-color: #f0f0f0;
  font-weight: bold;
}}

td {{
  padding: 6pt;
  border: 1pt solid #ccc;
}}

tr:nth-child(even) {{
  background-color: #fafafa;
}}

table caption {{
  font-weight: bold;
  margin-bottom: 6pt;
  text-align: left;
}}

/* Lists */
ul, ol {{
  margin: 8pt 0 8pt 20pt;
  padding: 0;
}}

li {{
  margin-bottom: 4pt;
}}

/* Code and preformatted text */
code {{
  font-family: "Courier New", Courier, monospace;
  font-size: 10pt;
  background-color: #f5f5f5;
  padding: 1pt 3pt;
}}

pre {{
  font-family: "Courier New", Courier, monospace;
  font-size: 10pt;
  background-color: #f5f5f5;
  padding: 8pt;
  page-break-inside: avoid;
  white-space: pre-wrap;
  word-wrap: break-word;
}}

/* Links - Blue color */
a {{
  color: #2563eb;
  text-decoration: none;
}}

a:hover {{
  text-decoration: underline;
}}

/* Blockquotes */
blockquote {{
  margin: 12pt 25pt;
  padding: 8pt 15pt;
  border-left: 3pt solid #ddd;
  background-color: #fafafa;
  font-style: italic;
}}

/* Table of contents - Pandoc generates this */
#TOC {{
  page-break-after: always;
  margin-bottom: 30pt;
}}

/* Main TOC items with bullet points */
#TOC > ul > li {{
  font-weight: bold;
  font-size: 12pt;
  margin-top: 12pt;
  list-style-type: disc;
}}

#TOC ul {{
  margin: 0;
  padding-left: 20pt;
}}

#TOC li {{
  margin: 4pt 0;
}}

/* TOC links - Blue color */
#TOC a {{
  text-decoration: none;
  color: #2563eb;
}}

/* Nested TOC items with circle bullets */
#TOC ul ul {{
  margin-left: 15pt;
  font-weight: normal;
  font-size: 11pt;
}}

#TOC ul ul > li {{
  list-style-type: circle;
}}

#TOC ul ul ul {{
  margin-left: 15pt;
  font-size: 10pt;
}}

#TOC ul ul ul > li {{
  list-style-type: square;
}}

/* Print optimizations */
@media print {{
  body {{
    background: white;
  }}

  .no-print {{
    display: none;
  }}

  h1, h2, h3, h4, h5, h6 {{
    page-break-after: avoid;
  }}

  table {{
    page-break-inside: avoid;
  }}
}}

/* Pandoc code block styling */
div.sourceCode {{
  background-color: #f5f5f5;
  padding: 8pt;
  page-break-inside: avoid;
  white-space: pre-wrap;
  word-wrap: break-word;
}}
'''


def generate_html(code_type: str, base_dir: Path) -> bool:
    """Generate HTML with TOC using Pandoc."""
    if code_type not in CODE_CONFIGS:
        print(f"Error: Unknown code type '{code_type}'")
        print(f"Available types: {', '.join(CODE_CONFIGS.keys())}")
        return False

    config = CODE_CONFIGS[code_type]
    input_md = base_dir / config['input_md']
    output_html = base_dir / config['output_html']

    if not input_md.exists():
        print(f"Error: Input file not found: {input_md}")
        return False

    # Generate CSS with document-specific headers
    css_content = generate_css_with_headers(config)

    # Create temporary CSS file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.css', delete=False) as f:
        f.write(css_content)
        css_file = f.name

    try:
        # Run Pandoc to generate HTML with TOC
        cmd = [
            'pandoc',
            str(input_md),
            '-o', str(output_html),
            f'--css={css_file}',
            '--toc',
            '--toc-depth=3',
            '--metadata', f'title={config["title"]}',
            '--standalone',
            '--embed-resources',
        ]

        print(f"Generating {code_type} HTML with Pandoc...")
        print(f"  Input: {input_md}")
        print(f"  Output: {output_html}")

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)

        if result.returncode != 0:
            print(f"Error: Pandoc failed with code {result.returncode}")
            if result.stderr:
                print(f"stderr: {result.stderr}")
            return False

        # Check output file size
        if output_html.exists():
            size_mb = output_html.stat().st_size / (1024 * 1024)
            print(f"  HTML generated successfully: {size_mb:.2f} MB")
        else:
            print("Error: Output file not created")
            return False

        return True

    except subprocess.TimeoutExpired:
        print("Error: Pandoc timed out after 10 minutes")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        # Clean up temporary CSS file
        Path(css_file).unlink(missing_ok=True)


def generate_pdf(code_type: str, base_dir: Path) -> bool:
    """Generate PDF from HTML using WeasyPrint."""
    if code_type not in CODE_CONFIGS:
        print(f"Error: Unknown code type '{code_type}'")
        return False

    config = CODE_CONFIGS[code_type]
    input_html = base_dir / config['output_html']
    output_pdf = base_dir / config['output_pdf']

    if not input_html.exists():
        print(f"Error: HTML file not found: {input_html}")
        print("Please generate HTML first")
        return False

    # Run WeasyPrint to generate PDF
    cmd = [
        'weasyprint',
        str(input_html),
        str(output_pdf),
        '--presentational-hints',
    ]

    print(f"Generating {code_type} PDF with WeasyPrint...")
    print(f"  Input: {input_html}")
    print(f"  Output: {output_pdf}")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)

        if result.returncode != 0:
            print(f"Error: WeasyPrint failed with code {result.returncode}")
            if result.stderr:
                print(f"stderr: {result.stderr}")
            return False

        # Check output file size
        if output_pdf.exists():
            size_mb = output_pdf.stat().st_size / (1024 * 1024)
            print(f"  PDF generated successfully: {size_mb:.2f} MB")
        else:
            print("Error: Output file not created")
            return False

        return True

    except subprocess.TimeoutExpired:
        print("Error: WeasyPrint timed out after 10 minutes")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_professional_pdf.py <CODE_TYPE> [--html-only|--pdf-only]")
        print(f"Available code types: {', '.join(CODE_CONFIGS.keys())}")
        print("\nOptions:")
        print("  --html-only  Generate only HTML (skip PDF)")
        print("  --pdf-only   Generate only PDF (requires HTML to exist)")
        sys.exit(1)

    code_type = sys.argv[1].upper()
    html_only = '--html-only' in sys.argv
    pdf_only = '--pdf-only' in sys.argv

    # Get project base directory
    script_dir = Path(__file__).parent
    base_dir = script_dir.parent

    print(f"Generating professional {code_type} documents...")
    print(f"Base directory: {base_dir}")
    print()

    success = True

    if not pdf_only:
        success = generate_html(code_type, base_dir)
        if not success:
            print("HTML generation failed")
            sys.exit(1)

    if not html_only:
        if pdf_only and not (base_dir / CODE_CONFIGS[code_type]['output_html']).exists():
            print("Error: HTML file must exist for --pdf-only mode")
            sys.exit(1)

        success = generate_pdf(code_type, base_dir)
        if not success:
            print("PDF generation failed")
            sys.exit(1)

    print("\nAll outputs generated successfully!")


if __name__ == '__main__':
    main()
