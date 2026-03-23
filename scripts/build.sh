#!/bin/bash
# Master build script for Secret Knowledge Tools
# Runs the full pipeline: parse -> generate site -> newsletter -> products -> social posts
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "============================================"
echo "  Secret Knowledge Tools - Build Pipeline"
echo "============================================"
echo ""

# Step 1: Parse README
echo "[1/5] Parsing README.md..."
python3 "$SCRIPT_DIR/parse_readme.py"
echo ""

# Step 2: Generate static site
echo "[2/5] Generating static site..."
python3 "$SCRIPT_DIR/generate_site.py"
echo ""

# Step 3: Generate newsletter (optional, needs network)
echo "[3/5] Generating newsletter..."
if [ "${SKIP_NEWSLETTER:-}" = "1" ]; then
    echo "  Skipping newsletter (SKIP_NEWSLETTER=1)"
else
    python3 "$SCRIPT_DIR/curate_newsletter.py" || echo "  Warning: Newsletter generation had errors (network may be unavailable)"
fi
echo ""

# Step 4: Convert products to HTML/PDF
echo "[4/5] Converting digital products..."
python3 "$SCRIPT_DIR/md_to_pdf.py"
echo ""

# Step 5: Generate social media posts
echo "[5/5] Generating social media posts..."
python3 "$SCRIPT_DIR/tweet_generator.py"
echo ""

# Summary
echo "============================================"
echo "  Build Complete!"
echo "============================================"
echo ""
echo "Outputs:"
echo "  Site:       $PROJECT_DIR/site/output/"
echo "  Newsletter: $PROJECT_DIR/newsletter/output/"
echo "  Products:   $PROJECT_DIR/products/output/"
echo "  Social:     $PROJECT_DIR/social/output/"
echo ""
echo "Next steps:"
echo "  1. Deploy site/output/ to GitHub Pages, Netlify, or Vercel"
echo "  2. Copy newsletter HTML to Beehiiv"
echo "  3. Upload product PDFs to Gumroad"
echo "  4. Schedule social posts with Buffer or Hootsuite"
echo ""
echo "See MONETIZATION.md for full setup instructions."
