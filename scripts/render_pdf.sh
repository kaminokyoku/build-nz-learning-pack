#!/usr/bin/env bash
# Render an HTML learning pack to PDF with headless Chrome.
# Usage: render_pdf.sh <input.html> [output.pdf]
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "usage: render_pdf.sh <input.html> [output.pdf]" >&2
  exit 1
fi

HTML="$1"
PDF="${2:-${HTML%.html}.pdf}"

if [ -z "${CHROME:-}" ]; then
  for candidate in \
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    "/Applications/Chromium.app/Contents/MacOS/Chromium" \
    "google-chrome" "google-chrome-stable" "chromium" "chromium-browser"; do
    if [ -x "$candidate" ] || command -v "$candidate" >/dev/null 2>&1; then
      CHROME="$candidate"
      break
    fi
  done
fi

if [ -z "${CHROME:-}" ]; then
  echo "Chrome/Chromium not found. Set CHROME=/path/to/chrome." >&2
  exit 1
fi

if [ ! -f "$HTML" ]; then
  echo "Input not found: $HTML" >&2
  exit 1
fi

mkdir -p "$(dirname "$PDF")"
HTML_URI="$(python3 -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).resolve().as_uri())' "$HTML")"
PDF_ABS="$(cd "$(dirname "$PDF")" && pwd)/$(basename "$PDF")"

"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$PDF_ABS" "$HTML_URI" 2>/dev/null

echo "Rendered: $PDF_ABS"
