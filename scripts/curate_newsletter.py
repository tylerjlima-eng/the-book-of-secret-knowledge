#!/usr/bin/env python3
"""
Newsletter content curator for Secret Knowledge Tools.

Aggregates content from RSS feeds of blogs/news sources linked in the repo,
selects top stories, and generates newsletter HTML ready for Beehiiv/Substack.
"""

import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import URLError
import html


SCRIPTS_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPTS_DIR.parent

# RSS feeds from blogs/news sources in the repo
# These are derived from the Blogs/Podcasts/Videos and Daily Knowledge sections
RSS_FEEDS = [
    {"name": "Krebs on Security", "url": "https://krebsonsecurity.com/feed/", "category": "Security News"},
    {"name": "The Hacker News", "url": "https://feeds.feedburner.com/TheHackersNews", "category": "Security News"},
    {"name": "Schneier on Security", "url": "https://www.schneier.com/feed/atom/", "category": "Security News"},
    {"name": "Troy Hunt", "url": "https://www.troyhunt.com/rss/", "category": "Security Blog"},
    {"name": "SANS ISC", "url": "https://isc.sans.edu/rssfeed.xml", "category": "Security News"},
    {"name": "Bleeping Computer", "url": "https://www.bleepingcomputer.com/feed/", "category": "Security News"},
    {"name": "Dark Reading", "url": "https://www.darkreading.com/rss.xml", "category": "Security News"},
    {"name": "Naked Security (Sophos)", "url": "https://nakedsecurity.sophos.com/feed/", "category": "Security News"},
    {"name": "AWS Blog", "url": "https://aws.amazon.com/blogs/aws/feed/", "category": "Cloud/DevOps"},
    {"name": "Docker Blog", "url": "https://www.docker.com/blog/feed/", "category": "Containers"},
    {"name": "Kubernetes Blog", "url": "https://kubernetes.io/feed.xml", "category": "Containers"},
    {"name": "DigitalOcean Blog", "url": "https://www.digitalocean.com/blog/feed", "category": "Cloud/DevOps"},
]

NEWSLETTER_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>
    body {{ font-family: -apple-system, sans-serif; background: #0d1117; color: #e6edf3; max-width: 600px; margin: 0 auto; padding: 20px; }}
    a {{ color: #58a6ff; }}
    h1 {{ font-size: 1.5rem; border-bottom: 1px solid #30363d; padding-bottom: 12px; }}
    h2 {{ font-size: 1.1rem; color: #8b949e; margin-top: 32px; text-transform: uppercase; letter-spacing: 1px; font-size: 0.8rem; }}
    .story {{ margin: 16px 0; padding: 16px; background: #161b22; border: 1px solid #30363d; border-radius: 8px; }}
    .story h3 {{ margin: 0 0 8px; font-size: 1rem; }}
    .story p {{ color: #8b949e; font-size: 0.9rem; margin: 0; }}
    .story .source {{ font-size: 0.75rem; color: #58a6ff; }}
    .tool-pick {{ background: linear-gradient(135deg, #1a1f2e, #1e2636); border: 1px solid #58a6ff; border-radius: 8px; padding: 20px; margin: 24px 0; text-align: center; }}
    .tool-pick h3 {{ color: #58a6ff; }}
    .cta {{ display: inline-block; background: #58a6ff; color: #fff; padding: 10px 24px; border-radius: 6px; text-decoration: none; font-weight: 600; }}
    .footer {{ margin-top: 40px; padding-top: 20px; border-top: 1px solid #30363d; font-size: 0.8rem; color: #8b949e; text-align: center; }}
  </style>
</head>
<body>
  <h1>Secret Knowledge Weekly #{issue_number}</h1>
  <p style="color: #8b949e;">{date} &middot; Your curated digest of cybersecurity, DevOps, and IT tools.</p>

  {tool_of_week}

  {sections}

  <div class="tool-pick">
    <h3>Browse All {total_tools}+ Tools</h3>
    <p style="color: #8b949e; margin-bottom: 16px;">Discover the best cybersecurity and DevOps tools, curated from The Book of Secret Knowledge.</p>
    <a href="{site_url}" class="cta">Explore Tools</a>
  </div>

  <div class="footer">
    <p>You're receiving this because you subscribed to Secret Knowledge Weekly.</p>
    <p><a href="{{{{unsubscribe_url}}}}">Unsubscribe</a> &middot; <a href="{site_url}">Website</a></p>
  </div>
</body>
</html>"""


def fetch_feed(feed_info):
    """Fetch and parse an RSS/Atom feed. Returns list of articles."""
    articles = []
    try:
        req = Request(feed_info["url"], headers={"User-Agent": "SecretKnowledgeBot/1.0"})
        with urlopen(req, timeout=10) as response:
            content = response.read()

        root = ET.fromstring(content)

        # Handle RSS 2.0
        for item in root.findall(".//item")[:5]:
            title_el = item.find("title")
            link_el = item.find("link")
            desc_el = item.find("description")
            pub_el = item.find("pubDate")

            if title_el is not None and link_el is not None:
                desc = ""
                if desc_el is not None and desc_el.text:
                    desc = re.sub(r"<[^>]+>", "", desc_el.text)[:200]
                    desc = html.unescape(desc).strip()

                articles.append({
                    "title": html.unescape(title_el.text or ""),
                    "url": link_el.text or "",
                    "description": desc,
                    "source": feed_info["name"],
                    "category": feed_info["category"],
                    "date": pub_el.text if pub_el is not None else "",
                })

        # Handle Atom
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        for entry in root.findall(".//atom:entry", ns)[:5]:
            title_el = entry.find("atom:title", ns)
            link_el = entry.find("atom:link", ns)
            summary_el = entry.find("atom:summary", ns)

            if title_el is not None and link_el is not None:
                desc = ""
                if summary_el is not None and summary_el.text:
                    desc = re.sub(r"<[^>]+>", "", summary_el.text)[:200]
                    desc = html.unescape(desc).strip()

                articles.append({
                    "title": html.unescape(title_el.text or ""),
                    "url": link_el.get("href", ""),
                    "description": desc,
                    "source": feed_info["name"],
                    "category": feed_info["category"],
                    "date": "",
                })

    except (URLError, ET.ParseError, Exception) as e:
        print(f"  Warning: Could not fetch {feed_info['name']}: {e}")

    return articles


def generate_newsletter(articles, tool_data, issue_number=1, site_url="#"):
    """Generate newsletter HTML from curated articles."""
    # Group by category
    by_category = {}
    for a in articles:
        cat = a["category"]
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(a)

    # Build sections
    sections_html = ""
    for cat, cat_articles in by_category.items():
        stories = ""
        for a in cat_articles[:3]:  # Max 3 per category
            stories += f"""
    <div class="story">
      <h3><a href="{a['url']}">{a['title']}</a></h3>
      <p>{a['description']}</p>
      <span class="source">{a['source']}</span>
    </div>"""

        sections_html += f"""
  <h2>{cat}</h2>
  {stories}"""

    # Tool of the week (random from data)
    import random
    tools = tool_data.get("tools", [])
    featured = random.choice(tools) if tools else {"name": "Nmap", "url": "#", "description": "Network scanner"}
    tool_of_week = f"""
  <div class="tool-pick">
    <h3>Tool of the Week: {featured['name']}</h3>
    <p style="color: #8b949e; margin-bottom: 12px;">{featured['description']}</p>
    <a href="{site_url}/tools/{featured.get('slug', '')}.html" class="cta">Read Review</a>
  </div>"""

    newsletter_html = NEWSLETTER_TEMPLATE.format(
        issue_number=issue_number,
        date=datetime.now().strftime("%B %d, %Y"),
        tool_of_week=tool_of_week,
        sections=sections_html,
        total_tools=tool_data.get("metadata", {}).get("total_tools", 900),
        site_url=site_url,
    )

    return newsletter_html


def main():
    print("Secret Knowledge Newsletter Curator")
    print("=" * 40)

    # Load tool data
    data_path = SCRIPTS_DIR / "tools_data.json"
    if data_path.exists():
        with open(data_path, "r") as f:
            tool_data = json.load(f)
    else:
        print("Warning: tools_data.json not found. Run parse_readme.py first.")
        tool_data = {"tools": [], "metadata": {"total_tools": 0}}

    # Fetch RSS feeds
    print("\nFetching RSS feeds...")
    all_articles = []
    for feed in RSS_FEEDS:
        print(f"  Fetching {feed['name']}...")
        articles = fetch_feed(feed)
        all_articles.extend(articles)
        print(f"    Got {len(articles)} articles")

    print(f"\nTotal articles fetched: {len(all_articles)}")

    # Generate newsletter
    print("\nGenerating newsletter HTML...")
    newsletter_html = generate_newsletter(
        all_articles,
        tool_data,
        issue_number=1,
        site_url="https://YOUR_DOMAIN.com",
    )

    # Save output
    output_dir = PROJECT_DIR / "newsletter" / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"issue-{datetime.now().strftime('%Y-%m-%d')}.html"
    output_path.write_text(newsletter_html)

    # Also save articles as JSON for reference
    articles_path = output_dir / f"articles-{datetime.now().strftime('%Y-%m-%d')}.json"
    with open(articles_path, "w") as f:
        json.dump(all_articles, f, indent=2)

    print(f"Newsletter saved to: {output_path}")
    print(f"Articles data saved to: {articles_path}")


if __name__ == "__main__":
    main()
