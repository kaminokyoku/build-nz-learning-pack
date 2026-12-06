#!/usr/bin/env python3
"""Verify a learning pack before delivery.

Checks:
  - number of <section class="sheet"> blocks in the HTML
  - PDF page count (compressed PDFs handled)
  - expected page count (optional)
  - any CJK-range characters in the HTML
  - if PDF pages != sheet count, measures each sheet in headless Chrome
    and lists the sheets that overflow an A4 page

Exit code 0 = PASS, 1 = FAIL.
"""
import argparse
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

PAGE_PX = 297 / 25.4 * 96  # A4 height at 96 dpi = 1122.5 px
CJK_RANGES = ((0x3000, 0x303F), (0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF), (0xFF00, 0xFFEF))
CHROME_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

MEASURE_SCRIPT = """
<script>
window.addEventListener('load',()=>{
  const vals=[...document.querySelectorAll('.sheet')].map((s,i)=>`S${i+1}=${Math.round(s.scrollHeight)}`).join(' ');
  const p=document.createElement('pre'); p.id='measure'; p.textContent=vals; document.body.appendChild(p);
});
</script>
"""


def find_chrome(explicit=None):
    candidates = [explicit] if explicit else []
    candidates += CHROME_PATHS
    for path in candidates:
        if path and Path(path).exists():
            return path
    return None


def count_sheets(html):
    return len(re.findall(r'<section[^>]*class="[^"]*\bsheet\b', html))


def count_pages(pdf):
    data = Path(pdf).read_bytes()
    pages = len(re.findall(rb"/Type\s*/Page[^s]", data))
    if pages == 0:
        counts = [int(x) for x in re.findall(rb"/Count\s+(\d+)", data)]
        pages = max(counts) if counts else 0
    return pages


def cjk_stats(text):
    stats = {}
    for ch in text:
        code = ord(ch)
        if any(lo <= code <= hi for lo, hi in CJK_RANGES):
            name = unicodedata.name(ch, "U+%04X" % code)
            stats[name] = stats.get(name, 0) + 1
    return stats


def measure_sheets(html_path, chrome):
    src = Path(html_path).read_text(encoding="utf-8")
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as handle:
        handle.write(src.replace("</body>", MEASURE_SCRIPT + "</body>"))
        tmp = Path(handle.name)
    try:
        proc = subprocess.run(
            [chrome, "--headless=new", "--disable-gpu", "--virtual-time-budget=3000", "--dump-dom", tmp.as_uri()],
            capture_output=True, text=True, timeout=90,
        )
        match = re.search(r'<pre id="measure">(.*?)</pre>', proc.stdout, re.S)
        if not match:
            return None
        results = []
        for token in match.group(1).split():
            sheet, px = token.split("=")
            results.append((int(sheet[1:]), int(px)))
        return results
    except Exception:
        return None
    finally:
        tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--html", required=True)
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--expected-pages", type=int, help="Fail unless the PDF has exactly this many pages")
    parser.add_argument("--chrome", help="Explicit Chrome/Chromium binary path")
    args = parser.parse_args()

    html_path = Path(args.html)
    pdf_path = Path(args.pdf)
    if not html_path.exists() or not pdf_path.exists():
        sys.exit(f"Missing file: {html_path if not html_path.exists() else pdf_path}")

    html = html_path.read_text(encoding="utf-8")
    sheets = count_sheets(html)
    pages = count_pages(pdf_path)
    problems = []

    print(f"Sheets: {sheets} | PDF pages: {pages}", end="")
    if args.expected_pages is not None:
        print(f" | Expected: {args.expected_pages}")
    else:
        print()

    if args.expected_pages is not None and pages != args.expected_pages:
        problems.append(f"PDF has {pages} pages, expected {args.expected_pages}.")

    if sheets != pages:
        problems.append(f"Sheet count ({sheets}) does not match PDF pages ({pages}); at least one sheet overflows.")

    cjk = cjk_stats(html)
    if cjk:
        detail = ", ".join(f"{name} x{count}" for name, count in sorted(cjk.items()))
        problems.append(f"CJK characters found: {detail}.")
        print(f"CJK scan: FAIL ({sum(cjk.values())} characters)")
    else:
        print("CJK scan: clean (0 characters)")

    if sheets != pages:
        chrome = find_chrome(args.chrome)
        if chrome:
            measured = measure_sheets(html_path, chrome)
            if measured:
                over = [(n, px) for n, px in measured if px > PAGE_PX + 1]
                if over:
                    print("Sheets over the A4 screen height (measure print separately):")
                    for n, px in sorted(over, key=lambda x: -x[1]):
                        print(f"  sheet {n}: {px}px (limit {PAGE_PX:.0f}px, over by {px - PAGE_PX:.0f}px)")
                    problems.append(f"{len(over)} sheet(s) measure above A4 height; trim content.")
                else:
                    print("No sheet exceeds A4 screen height; check print padding and re-render.")
            else:
                print("Could not measure sheets automatically.")
        else:
            print("Chrome not found; skipping overflow measurement.")

    if problems:
        print("\nRESULT: FAIL")
        for problem in problems:
            print(f"- {problem}")
        sys.exit(1)

    print("\nRESULT: PASS — page count, sheet count and language check are clean.")
    sys.exit(0)


if __name__ == "__main__":
    main()
