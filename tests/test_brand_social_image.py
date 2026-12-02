from pathlib import Path

from scripts.apply_brand_social_image import SOCIAL_IMAGE, apply_to_directory, rewrite_html


def test_replaces_existing_social_images_and_adds_missing_variants():
    html = """<html><head>
      <meta property="og:image" content="https://example.com/old.jpg">
      <meta property="og:image:width" content="1200">
      <meta name="twitter:image" content="https://example.com/old.jpg">
    </head><body></body></html>"""

    updated = rewrite_html(html)

    assert "old.jpg" not in updated
    assert updated.count(f'property="og:image" content="{SOCIAL_IMAGE}"') == 1
    assert updated.count(f'name="twitter:image" content="{SOCIAL_IMAGE}"') == 1
    assert 'property="og:image:type" content="image/jpeg"' in updated
    assert 'property="og:image:width" content="1200"' in updated
    assert 'property="og:image:height" content="343"' in updated


def test_applies_social_image_to_every_built_html_page(tmp_path: Path):
    pages = [tmp_path / "index.html", tmp_path / "calendar-next" / "index.html"]
    for page in pages:
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text("<html><head><title>Page</title></head><body></body></html>")

    changed, skipped = apply_to_directory(tmp_path)

    assert (changed, skipped) == (2, 0)
    assert all(SOCIAL_IMAGE in page.read_text() for page in pages)
