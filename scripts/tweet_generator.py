#!/usr/bin/env python3
"""
Social media post generator for Secret Knowledge Tools.

Generates tweet-sized posts highlighting tools from the repo,
ready to copy-paste or integrate with a social media scheduling API.
"""

import json
import random
from datetime import datetime
from pathlib import Path


SCRIPTS_DIR = Path(__file__).parent

# Post templates for variety
TEMPLATES = [
    "{name} - {description}\n\nOne of {total}+ tools curated in our collection.\n\n{url}\n\n#cybersecurity #devops #infosec",
    "Tool spotlight: {name}\n\n{description}\n\nFull review: {review_url}\n\n#sysadmin #security #tools",
    "Looking for a great {subcategory} tool?\n\nCheck out {name}: {description}\n\n{url}\n\n#{category_tag} #opensource",
    "Did you know about {name}?\n\n{description}\n\nWe've reviewed {total}+ tools for IT pros.\n\n{review_url}\n\n#infosec #devops",
    "{name} is a must-have for {subcategory}.\n\n{description}\n\n{url}\n\n#cybersecurity #{category_tag}",
]

# LinkedIn templates (longer format)
LINKEDIN_TEMPLATES = [
    """Tool Review: {name}

{description}

This is one of {total}+ tools we've curated for cybersecurity and DevOps professionals. Whether you're a pentester, sysadmin, or DevOps engineer, having the right tools makes all the difference.

Category: {category} > {subcategory}

Check it out: {url}

Full review: {review_url}

#cybersecurity #devops #infosec #sysadmin #tools""",
]


def load_data():
    data_path = SCRIPTS_DIR / "tools_data.json"
    with open(data_path, "r") as f:
        return json.load(f)


def slugify_tag(text):
    return text.lower().replace(" ", "").replace("/", "").replace("-", "")


def generate_posts(data, count=7, site_url="https://YOUR_DOMAIN.com"):
    """Generate a week's worth of social media posts."""
    tools = data["tools"]
    total = data["metadata"]["total_tools"]

    # Select diverse tools (different categories)
    selected = []
    categories_used = set()
    shuffled = tools.copy()
    random.shuffle(shuffled)

    for tool in shuffled:
        if tool["category"] not in categories_used or len(selected) < count:
            selected.append(tool)
            categories_used.add(tool["category"])
        if len(selected) >= count:
            break

    posts = {"twitter": [], "linkedin": []}

    for tool in selected:
        template = random.choice(TEMPLATES)
        review_url = f"{site_url}/tools/{tool['slug']}.html"
        category_tag = slugify_tag(tool["category"])

        tweet = template.format(
            name=tool["name"],
            description=tool["description"][:200],
            url=tool["url"],
            review_url=review_url,
            total=total,
            subcategory=tool["subcategory"],
            category=tool["category"],
            category_tag=category_tag,
        )

        # Truncate to 280 chars for Twitter
        if len(tweet) > 280:
            lines = tweet.split("\n")
            tweet = "\n".join(lines[:4])
            if len(tweet) > 280:
                tweet = tweet[:277] + "..."

        posts["twitter"].append({
            "text": tweet,
            "tool": tool["name"],
            "category": tool["category"],
        })

        # LinkedIn post
        li_template = random.choice(LINKEDIN_TEMPLATES)
        li_post = li_template.format(
            name=tool["name"],
            description=tool["description"],
            url=tool["url"],
            review_url=review_url,
            total=total,
            subcategory=tool["subcategory"],
            category=tool["category"],
        )
        posts["linkedin"].append({
            "text": li_post,
            "tool": tool["name"],
            "category": tool["category"],
        })

    return posts


def main():
    print("Social Media Post Generator")
    print("=" * 40)

    data = load_data()
    posts = generate_posts(data, count=7)

    output_dir = SCRIPTS_DIR.parent / "social" / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    date_str = datetime.now().strftime("%Y-%m-%d")

    # Save posts
    output_path = output_dir / f"posts-{date_str}.json"
    with open(output_path, "w") as f:
        json.dump(posts, f, indent=2)

    # Print preview
    print(f"\nGenerated {len(posts['twitter'])} Twitter posts and {len(posts['linkedin'])} LinkedIn posts\n")

    print("Twitter Posts Preview:")
    print("-" * 40)
    for i, post in enumerate(posts["twitter"], 1):
        print(f"\n--- Day {i}: {post['tool']} ({post['category']}) ---")
        print(post["text"])
        print(f"[{len(post['text'])} chars]")

    print(f"\nSaved to: {output_path}")
    print("\nTip: Use a scheduler like Buffer (https://buffer.com) or")
    print("Hootsuite (https://hootsuite.com) to auto-post these weekly.")


if __name__ == "__main__":
    main()
