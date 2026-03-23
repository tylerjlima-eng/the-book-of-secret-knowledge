#!/usr/bin/env python3
"""
Parse the Book of Secret Knowledge README.md into structured JSON data.

Extracts all tools/resources with their names, URLs, descriptions, categories,
and subcategories from the HTML-formatted README.
"""

import json
import re
import sys
from pathlib import Path


def parse_readme(readme_path: str) -> dict:
    """Parse README.md and extract all tool entries into structured data."""
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.split("\n")

    tools = []
    categories = []
    current_chapter = None
    current_subcategory = None

    # Pattern: #### Chapter Name (h4 = main chapter)
    chapter_re = re.compile(r"^####\s+(.+?)(?:\s+&nbsp;\[<sup>|$)")
    # Pattern: ##### :black_small_square: Subcategory Name (h5 = subcategory)
    subcategory_re = re.compile(
        r"^#####\s+:black_small_square:\s+(.+?)(?:\s*$)"
    )
    # Pattern: <a href="URL"><b>Name</b></a> - Description
    tool_re = re.compile(
        r'<a href="([^"]+)"[^>]*><b>([^<]+)</b></a>\s*-\s*(.+?)(?:<br>|$)'
    )

    for line in lines:
        line = line.strip()

        # Check for chapter headers
        chapter_match = chapter_re.match(line)
        if chapter_match:
            raw = chapter_match.group(1).strip()
            # Clean emoji codes
            current_chapter = re.sub(r":[a-z_]+:", "", raw).strip()
            current_subcategory = None
            if current_chapter and current_chapter not in [
                c["name"] for c in categories
            ]:
                categories.append(
                    {"name": current_chapter, "subcategories": []}
                )
            continue

        # Check for subcategory headers
        sub_match = subcategory_re.match(line)
        if sub_match:
            current_subcategory = sub_match.group(1).strip()
            if current_chapter and categories:
                cat = next(
                    (c for c in categories if c["name"] == current_chapter),
                    None,
                )
                if cat and current_subcategory not in cat["subcategories"]:
                    cat["subcategories"].append(current_subcategory)
            continue

        # Check for tool entries
        tool_matches = tool_re.findall(line)
        for url, name, description in tool_matches:
            # Clean up description
            desc = description.strip()
            desc = re.sub(r"<[^>]+>", "", desc)  # Remove HTML tags
            desc = desc.replace("&nbsp;", " ").strip()
            desc = desc.rstrip(".")

            tool_entry = {
                "name": name.strip(),
                "url": url.strip(),
                "description": desc,
                "category": current_chapter or "Uncategorized",
                "subcategory": current_subcategory or "General",
            }
            tools.append(tool_entry)

    # Generate slug for each tool
    for tool in tools:
        slug = re.sub(r"[^a-z0-9]+", "-", tool["name"].lower()).strip("-")
        tool["slug"] = slug

    result = {
        "metadata": {
            "source": "The Book of Secret Knowledge",
            "source_url": "https://github.com/trimstray/the-book-of-secret-knowledge",
            "license": "MIT",
            "total_tools": len(tools),
            "total_categories": len(categories),
        },
        "categories": categories,
        "tools": tools,
    }

    return result


def main():
    readme_path = Path(__file__).parent.parent / "README.md"
    if len(sys.argv) > 1:
        readme_path = Path(sys.argv[1])

    if not readme_path.exists():
        print(f"Error: {readme_path} not found", file=sys.stderr)
        sys.exit(1)

    data = parse_readme(str(readme_path))

    output_path = Path(__file__).parent / "tools_data.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Parsed {data['metadata']['total_tools']} tools across "
          f"{data['metadata']['total_categories']} categories")
    print(f"Output written to {output_path}")

    # Print category summary
    for cat in data["categories"]:
        tool_count = len(
            [t for t in data["tools"] if t["category"] == cat["name"]]
        )
        print(f"  {cat['name']}: {tool_count} tools, "
              f"{len(cat['subcategories'])} subcategories")


if __name__ == "__main__":
    main()
