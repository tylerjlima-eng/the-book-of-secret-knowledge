#!/usr/bin/env python3
"""
Static site generator for Secret Knowledge Tools.

Reads parsed tool data (tools_data.json) and generates a complete static website
with category pages, individual tool review pages, and an index page.
"""

import json
import os
import re
import shutil
from pathlib import Path


SCRIPTS_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPTS_DIR.parent
SITE_DIR = PROJECT_DIR / "site"
TEMPLATES_DIR = SITE_DIR / "templates"
OUTPUT_DIR = SITE_DIR / "output"

# Configuration - update these after setting up accounts
CONFIG = {
    "BASE_URL": "",  # Set to your domain, e.g. https://secretknowledge.tools
    "NEWSLETTER_URL": "#newsletter",  # Replace with Beehiiv URL
    "GUMROAD_URL": "#products",  # Replace with Gumroad store URL
    "ANALYTICS_SCRIPT": "",  # Replace with GA4 script tag
}


def load_data():
    data_path = SCRIPTS_DIR / "tools_data.json"
    with open(data_path, "r") as f:
        return json.load(f)


def load_affiliate_config():
    config_path = SCRIPTS_DIR / "affiliate_config.json"
    with open(config_path, "r") as f:
        return json.load(f)


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def render_template(template_name, replacements):
    template_path = TEMPLATES_DIR / template_name
    with open(template_path, "r") as f:
        html = f.read()
    for key, value in replacements.items():
        html = html.replace(f"{{{{{key}}}}}", str(value))
    return html


def get_affiliate_url(tool_name, affiliates):
    programs = affiliates.get("affiliate_programs", {})
    if tool_name in programs:
        prog = programs[tool_name]
        url = prog.get("affiliate_url")
        if url and url != "YOUR_AFFILIATE_LINK":
            return url
    return None


def generate_tool_card(tool, affiliates):
    aff_url = get_affiliate_url(tool["name"], affiliates)
    visit_btn = ""
    if aff_url:
        visit_btn = (
            f'<a href="{aff_url}" class="btn btn-primary" '
            f'rel="nofollow sponsored">Try {tool["name"]}</a>'
        )

    return f"""
    <div class="tool-card">
      <h3><a href="/tools/{tool['slug']}.html">{tool['name']}</a></h3>
      <p>{tool['description']}</p>
      <div class="tags">
        <span class="tag">{tool['subcategory']}</span>
      </div>
      <div class="btn-row">
        {visit_btn}
        <a href="{tool['url']}" class="btn btn-secondary" rel="noopener" target="_blank">Official Site</a>
      </div>
    </div>"""


def generate_index(data, affiliates):
    categories = data["categories"]
    tools = data["tools"]

    # Category cards
    cards_html = ""
    for cat in categories:
        cat_tools = [t for t in tools if t["category"] == cat["name"]]
        if not cat_tools:
            continue
        slug = slugify(cat["name"])
        cards_html += f"""
        <a href="/{slug}.html" class="category-card">
          <h3>{cat['name']}</h3>
          <p class="count">{len(cat_tools)} tools &middot; {len(cat['subcategories'])} subcategories</p>
        </a>"""

    # Featured tools (pick tools that have affiliate programs or are popular)
    featured = []
    aff_names = set(affiliates.get("affiliate_programs", {}).keys())
    for t in tools:
        if t["name"] in aff_names:
            featured.append(t)
        if len(featured) >= 6:
            break
    # Fill with first tools if not enough affiliates
    if len(featured) < 6:
        for t in tools[:20]:
            if t not in featured:
                featured.append(t)
            if len(featured) >= 6:
                break

    featured_html = "".join(generate_tool_card(t, affiliates) for t in featured)

    replacements = {
        "TOTAL_TOOLS": str(data["metadata"]["total_tools"]),
        "TOTAL_CATEGORIES": str(data["metadata"]["total_categories"]),
        "CATEGORY_CARDS": cards_html,
        "FEATURED_TOOLS": featured_html,
        **CONFIG,
    }

    return render_template("index.html", replacements)


def generate_category_page(cat_name, data, affiliates):
    tools = [t for t in data["tools"] if t["category"] == cat_name]
    cat_info = next(
        (c for c in data["categories"] if c["name"] == cat_name), None
    )
    subcategories = cat_info["subcategories"] if cat_info else []

    # Build subcategory sections
    sections_html = ""
    for sub in subcategories:
        sub_tools = [t for t in tools if t["subcategory"] == sub]
        if not sub_tools:
            continue
        tools_html = "".join(
            generate_tool_card(t, affiliates) for t in sub_tools
        )
        sections_html += f"""
      <section style="margin-bottom: 40px;">
        <h2 style="margin-bottom: 16px;">{sub}</h2>
        <div class="tools-grid">
          {tools_html}
        </div>
      </section>"""

    # Uncategorized tools
    uncategorized = [t for t in tools if t["subcategory"] == "General"]
    if uncategorized:
        tools_html = "".join(
            generate_tool_card(t, affiliates) for t in uncategorized
        )
        sections_html += f"""
      <section style="margin-bottom: 40px;">
        <h2 style="margin-bottom: 16px;">General</h2>
        <div class="tools-grid">
          {tools_html}
        </div>
      </section>"""

    sponsor_banner = """
    <div class="sponsor-banner">
      <span>Want your tool featured here? <a href="/sponsor.html">Become a sponsor</a></span>
    </div>"""

    replacements = {
        "CATEGORY_NAME": cat_name,
        "CATEGORY_SLUG": slugify(cat_name),
        "TOOL_COUNT": str(len(tools)),
        "SUBCATEGORY_COUNT": str(len(subcategories)),
        "SUBCATEGORY_SECTIONS": sections_html,
        "SPONSOR_BANNER": sponsor_banner,
        **CONFIG,
    }

    return render_template("category.html", replacements)


def generate_tool_page(tool, data, affiliates):
    aff_url = get_affiliate_url(tool["name"], affiliates)
    affiliate_url = aff_url if aff_url else tool["url"]

    # Affiliate CTA block
    affiliate_cta = ""
    if aff_url:
        affiliate_cta = f"""
        <div class="newsletter-cta" style="margin: 32px 0;">
          <h3>Try {tool['name']}</h3>
          <p style="color: var(--text-muted);">Get started with {tool['name']} today.</p>
          <a href="{aff_url}" class="cta-btn" rel="nofollow sponsored">Get {tool['name']}</a>
        </div>"""

    # Related tools (same subcategory)
    related = [
        t for t in data["tools"]
        if t["subcategory"] == tool["subcategory"]
        and t["slug"] != tool["slug"]
    ][:4]
    related_html = "".join(
        generate_tool_card(t, affiliates) for t in related
    )

    replacements = {
        "TOOL_NAME": tool["name"],
        "TOOL_SLUG": tool["slug"],
        "TOOL_URL": tool["url"],
        "TOOL_DESCRIPTION": tool["description"],
        "TOOL_CATEGORY": tool["category"],
        "TOOL_SUBCATEGORY": tool["subcategory"],
        "CATEGORY_SLUG": slugify(tool["category"]),
        "AFFILIATE_URL": affiliate_url,
        "AFFILIATE_CTA": affiliate_cta,
        "RELATED_TOOLS": related_html,
        **CONFIG,
    }

    return render_template("tool_review.html", replacements)


def generate_categories_page(data):
    cats_html = ""
    for cat in data["categories"]:
        cat_tools = [t for t in data["tools"] if t["category"] == cat["name"]]
        if not cat_tools:
            continue
        slug = slugify(cat["name"])
        subs = ", ".join(cat["subcategories"][:5])
        if len(cat["subcategories"]) > 5:
            subs += f", +{len(cat['subcategories']) - 5} more"
        cats_html += f"""
        <a href="/{slug}.html" class="category-card">
          <h3>{cat['name']}</h3>
          <p class="count">{len(cat_tools)} tools</p>
          <p style="color: var(--text-muted); font-size: 0.8rem; margin-top: 8px;">{subs}</p>
        </a>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>All Categories - Secret Knowledge Tools</title>
  <link rel="stylesheet" href="css/style.css">
</head>
<body>
  <header>
    <div class="container">
      <a href="/" class="logo">Secret Knowledge Tools</a>
      <nav>
        <a href="/">Home</a>
        <a href="/categories.html">Categories</a>
        <a href="/newsletter.html">Newsletter</a>
        <a href="/sponsor.html">Sponsor</a>
      </nav>
    </div>
  </header>
  <main>
    <div class="container" style="padding: 60px 24px;">
      <h1>All Categories</h1>
      <p style="color: var(--text-muted); margin: 8px 0 32px;">{data['metadata']['total_tools']} tools across {data['metadata']['total_categories']} categories</p>
      <div class="category-grid">{cats_html}</div>
    </div>
  </main>
  <footer>
    <div class="container">
      <p>Built on <a href="https://github.com/trimstray/the-book-of-secret-knowledge">The Book of Secret Knowledge</a> (MIT License)</p>
    </div>
  </footer>
</body>
</html>"""


def main():
    print("Loading data...")
    data = load_data()
    affiliates = load_affiliate_config()

    # Clean and create output directory
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True)
    (OUTPUT_DIR / "tools").mkdir()
    (OUTPUT_DIR / "css").mkdir()

    # Copy CSS
    shutil.copy(SITE_DIR / "css" / "style.css", OUTPUT_DIR / "css" / "style.css")

    # Copy sponsor page
    shutil.copy(TEMPLATES_DIR / "sponsor.html", OUTPUT_DIR / "sponsor.html")

    # Generate index
    print("Generating index page...")
    index_html = generate_index(data, affiliates)
    (OUTPUT_DIR / "index.html").write_text(index_html)

    # Generate categories index
    print("Generating categories page...")
    cats_html = generate_categories_page(data)
    (OUTPUT_DIR / "categories.html").write_text(cats_html)

    # Generate category pages
    print("Generating category pages...")
    for cat in data["categories"]:
        cat_tools = [t for t in data["tools"] if t["category"] == cat["name"]]
        if not cat_tools:
            continue
        slug = slugify(cat["name"])
        html = generate_category_page(cat["name"], data, affiliates)
        (OUTPUT_DIR / f"{slug}.html").write_text(html)
        print(f"  {cat['name']} ({len(cat_tools)} tools)")

    # Generate tool pages
    print("Generating tool review pages...")
    count = 0
    for tool in data["tools"]:
        html = generate_tool_page(tool, data, affiliates)
        (OUTPUT_DIR / "tools" / f"{tool['slug']}.html").write_text(html)
        count += 1

    print(f"\nSite generated successfully!")
    print(f"  {count} tool pages")
    print(f"  {len([c for c in data['categories'] if any(t['category'] == c['name'] for t in data['tools'])])} category pages")
    print(f"  Output: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
