#!/usr/bin/env python3
"""
Markdown to styled HTML converter for digital products.

Converts markdown cheatsheets into styled, print-ready HTML files
that can be saved as PDF from any browser (Ctrl+P -> Save as PDF).

For full PDF generation, install weasyprint: pip install weasyprint
"""

import re
import sys
from pathlib import Path


SCRIPTS_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPTS_DIR.parent
PRODUCTS_DIR = PROJECT_DIR / "products"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{title}</title>
  <style>
    @page {{
      size: A4;
      margin: 1.5cm;
    }}
    body {{
      font-family: 'Segoe UI', -apple-system, sans-serif;
      font-size: 11pt;
      line-height: 1.5;
      color: #1a1a2e;
      max-width: 210mm;
      margin: 0 auto;
      padding: 20px;
    }}
    h1 {{
      font-size: 22pt;
      color: #16213e;
      border-bottom: 3px solid #0f3460;
      padding-bottom: 8px;
      margin-bottom: 16px;
    }}
    h2 {{
      font-size: 16pt;
      color: #0f3460;
      margin-top: 24px;
      border-bottom: 1px solid #e0e0e0;
      padding-bottom: 4px;
    }}
    h3 {{
      font-size: 13pt;
      color: #533483;
      margin-top: 16px;
    }}
    h4 {{
      font-size: 11pt;
      color: #e94560;
      margin-top: 12px;
    }}
    code {{
      font-family: 'Fira Code', 'Consolas', 'Monaco', monospace;
      font-size: 9.5pt;
      background: #f4f4f8;
      padding: 1px 4px;
      border-radius: 3px;
      color: #e94560;
    }}
    pre {{
      background: #1a1a2e;
      color: #e6e6e6;
      padding: 12px 16px;
      border-radius: 6px;
      overflow-x: auto;
      font-size: 9pt;
      line-height: 1.4;
      margin: 8px 0;
      page-break-inside: avoid;
    }}
    pre code {{
      background: none;
      color: #e6e6e6;
      padding: 0;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 8px 0;
      font-size: 10pt;
      page-break-inside: avoid;
    }}
    th {{
      background: #0f3460;
      color: white;
      padding: 8px 12px;
      text-align: left;
      font-weight: 600;
    }}
    td {{
      padding: 6px 12px;
      border-bottom: 1px solid #e0e0e0;
    }}
    tr:nth-child(even) td {{
      background: #f8f9fa;
    }}
    ul, ol {{
      padding-left: 24px;
    }}
    li {{
      margin: 2px 0;
    }}
    hr {{
      border: none;
      border-top: 2px solid #e0e0e0;
      margin: 24px 0;
    }}
    .footer {{
      margin-top: 32px;
      padding-top: 12px;
      border-top: 1px solid #e0e0e0;
      font-size: 9pt;
      color: #888;
      text-align: center;
    }}
    em {{
      color: #888;
      font-style: italic;
    }}
    @media print {{
      body {{ padding: 0; }}
      pre {{ page-break-inside: avoid; }}
      table {{ page-break-inside: avoid; }}
      h2, h3 {{ page-break-after: avoid; }}
    }}
  </style>
</head>
<body>
{content}
<div class="footer">
  <p>Secret Knowledge Tools &mdash; Premium Cheatsheet</p>
  <p>Based on The Book of Secret Knowledge (MIT License)</p>
</div>
</body>
</html>"""


def md_to_html(markdown_text):
    """Convert markdown to HTML (simple parser, no dependencies)."""
    lines = markdown_text.split("\n")
    html_parts = []
    in_code_block = False
    in_table = False
    in_list = False
    table_rows = []
    list_items = []

    i = 0
    while i < len(lines):
        line = lines[i]

        # Code blocks
        if line.strip().startswith("```"):
            if in_code_block:
                html_parts.append("</code></pre>")
                in_code_block = False
            else:
                in_code_block = True
                html_parts.append("<pre><code>")
            i += 1
            continue

        if in_code_block:
            escaped = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            html_parts.append(escaped)
            i += 1
            continue

        # Empty lines
        if not line.strip():
            if in_table:
                html_parts.append("</tbody></table>")
                in_table = False
            if in_list:
                html_parts.append("</ul>")
                in_list = False
            i += 1
            continue

        # Headers
        header_match = re.match(r"^(#{1,6})\s+(.+)$", line)
        if header_match:
            level = len(header_match.group(1))
            text = header_match.group(2)
            html_parts.append(f"<h{level}>{inline_format(text)}</h{level}>")
            i += 1
            continue

        # Tables
        if "|" in line and line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not in_table:
                # Check if next line is separator
                if i + 1 < len(lines) and re.match(r"^\|[\s\-:|]+\|$", lines[i + 1].strip()):
                    html_parts.append("<table><thead><tr>")
                    for cell in cells:
                        html_parts.append(f"<th>{inline_format(cell)}</th>")
                    html_parts.append("</tr></thead><tbody>")
                    in_table = True
                    i += 2  # Skip separator line
                    continue
            else:
                html_parts.append("<tr>")
                for cell in cells:
                    html_parts.append(f"<td>{inline_format(cell)}</td>")
                html_parts.append("</tr>")
                i += 1
                continue

        # Horizontal rule
        if re.match(r"^---+$", line.strip()):
            html_parts.append("<hr>")
            i += 1
            continue

        # List items
        if re.match(r"^\s*[-*]\s", line):
            if not in_list:
                html_parts.append("<ul>")
                in_list = True
            text = re.sub(r"^\s*[-*]\s", "", line)
            html_parts.append(f"<li>{inline_format(text)}</li>")
            i += 1
            continue

        # Numbered list
        if re.match(r"^\s*\d+\.\s", line):
            text = re.sub(r"^\s*\d+\.\s", "", line)
            html_parts.append(f"<li>{inline_format(text)}</li>")
            i += 1
            continue

        # Regular paragraph
        html_parts.append(f"<p>{inline_format(line)}</p>")
        i += 1

    if in_code_block:
        html_parts.append("</code></pre>")
    if in_table:
        html_parts.append("</tbody></table>")
    if in_list:
        html_parts.append("</ul>")

    return "\n".join(html_parts)


def inline_format(text):
    """Apply inline markdown formatting."""
    # Bold
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    # Italic
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    # Inline code
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    # Links
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def convert_file(md_path, output_dir=None):
    """Convert a markdown file to styled HTML."""
    md_path = Path(md_path)
    if output_dir is None:
        output_dir = md_path.parent / "output"
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(md_path, "r") as f:
        md_content = f.read()

    # Extract title from first H1
    title_match = re.search(r"^#\s+(.+)$", md_content, re.MULTILINE)
    title = title_match.group(1) if title_match else md_path.stem

    html_content = md_to_html(md_content)
    full_html = HTML_TEMPLATE.format(title=title, content=html_content)

    output_path = output_dir / f"{md_path.stem}.html"
    output_path.write_text(full_html)

    return output_path


def main():
    print("Markdown to PDF-ready HTML Converter")
    print("=" * 40)

    if len(sys.argv) > 1:
        # Convert specific file
        for path in sys.argv[1:]:
            output = convert_file(path)
            print(f"  {path} -> {output}")
        return

    # Convert all products
    if not PRODUCTS_DIR.exists():
        print(f"Error: {PRODUCTS_DIR} not found")
        sys.exit(1)

    output_dir = PRODUCTS_DIR / "output"
    md_files = list(PRODUCTS_DIR.glob("*.md"))

    if not md_files:
        print("No markdown files found in products/")
        sys.exit(1)

    for md_file in md_files:
        output = convert_file(md_file, output_dir)
        print(f"  {md_file.name} -> {output}")

    print(f"\n{len(md_files)} files converted")
    print(f"Output: {output_dir}")
    print("\nTo save as PDF: Open each HTML file in a browser and press Ctrl+P -> Save as PDF")
    print("For automated PDF generation, install weasyprint: pip install weasyprint")


if __name__ == "__main__":
    main()
