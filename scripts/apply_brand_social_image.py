#!/usr/bin/env python3
"""Apply the canonical Code Collective social image to every built HTML page."""

from pathlib import Path
import re
import sys


SOCIAL_IMAGE = "https://codecollective.us/images/namebanner_social.jpg"
SOCIAL_IMAGE_ALT = "Code Collective name banner"

SOCIAL_IMAGE_META = re.compile(
    r"<meta\b(?=[^>]*(?:property|name)\s*=\s*['\"](?:og:image(?::[^'\"]+)?|twitter:image(?::[^'\"]+)?)['\"])[^>]*>\s*",
    re.IGNORECASE,
)

SOCIAL_TAGS = f"""    <meta property="og:image" content="{SOCIAL_IMAGE}" />
    <meta property="og:image:secure_url" content="{SOCIAL_IMAGE}" />
    <meta property="og:image:type" content="image/jpeg" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="343" />
    <meta property="og:image:alt" content="{SOCIAL_IMAGE_ALT}" />
    <meta name="twitter:image" content="{SOCIAL_IMAGE}" />
    <meta name="twitter:image:alt" content="{SOCIAL_IMAGE_ALT}" />
"""


def rewrite_html(html: str) -> str:
    if not re.search(r"</head\s*>", html, re.IGNORECASE):
        return html
    html = SOCIAL_IMAGE_META.sub("", html)
    return re.sub(r"</head\s*>", f"{SOCIAL_TAGS}</head>", html, count=1, flags=re.IGNORECASE)


def apply_to_directory(root: Path) -> tuple[int, int]:
    changed = 0
    skipped = 0
    for path in root.rglob("*.html"):
        original = path.read_text(encoding="utf-8", errors="replace")
        updated = rewrite_html(original)
        if updated == original:
            skipped += 1
            continue
        path.write_text(updated, encoding="utf-8")
        changed += 1
    return changed, skipped


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: apply_brand_social_image.py BUILD_DIRECTORY")
    root = Path(sys.argv[1])
    if not root.is_dir():
        raise SystemExit(f"build directory does not exist: {root}")
    changed, skipped = apply_to_directory(root)
    print(f"[cloudflare] applied brand social image to {changed} HTML pages ({skipped} without a head)")


if __name__ == "__main__":
    main()
