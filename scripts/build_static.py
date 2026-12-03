"""
Static build for Netlify.

Netlify can't run the Flask server, so this script loads the real app and
renders its public pages (Home, About, Features, Contact) to plain HTML in
dist/, along with the static/ assets. Server-only features (login, uploads,
dashboards, matching, fairness audit) need a Python host and aren't included.
"""

from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"

sys.path.insert(0, str(ROOT))
from app import app  # noqa: E402

# URL path -> output file (Netlify's pretty URLs serve about.html at /about)
PAGES = {
    "/": "index.html",
    "/about": "about.html",
    "/features": "features.html",
    "/contact": "contact.html",
}


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    client = app.test_client()
    for path, filename in PAGES.items():
        response = client.get(path)
        if response.status_code != 200:
            sys.exit(f"Rendering {path} failed with HTTP {response.status_code}")
        (OUT / filename).write_bytes(response.data)
        print(f"Rendered {path} -> dist/{filename}")

    shutil.copytree(ROOT / "static", OUT / "static")
    print("Copied static/ -> dist/static")


if __name__ == "__main__":
    main()
