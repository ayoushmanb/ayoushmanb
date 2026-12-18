"""Draw a research metrics card (works, citations, h-index) from OpenAlex.

The author is looked up by ORCID. If OpenAlex cannot be reached, the
script exits with an error and leaves the existing card untouched.
"""

import os
import json
import html
import urllib.parse
import urllib.request
from pathlib import Path


# ============================================================
# Configuration
# ============================================================

ORCID = os.getenv("ORCID", "0009-0007-1750-4175")

# Optional: a free OpenAlex API key gives this script its own
# daily budget instead of sharing one per IP address.
API_KEY = os.getenv("OPENALEX_API_KEY", "").strip()

API = "https://api.openalex.org"

OUT = Path("generated")
OUT.mkdir(exist_ok=True)

WIDTH = 340
HEIGHT = 200

FONT = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"

TYPE_LABELS = {
    "article": "Article",
    "preprint": "Preprint",
    "dataset": "Software",
    "book-chapter": "Book chapter",
    "dissertation": "Dissertation",
}


# ============================================================
# OpenAlex helper
# ============================================================

def openalex(path, params=None):

    params = dict(params or {})

    if API_KEY:
        params["api_key"] = API_KEY

    url = f"{API}{path}"

    if params:
        url += "?" + urllib.parse.urlencode(params)

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "github-profile-research-card"},
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


# ============================================================
# Fetch data
# ============================================================

author = openalex(f"/authors/orcid:{ORCID}")

author_id = author["id"].rsplit("/", 1)[-1]

works_count = author.get("works_count", 0)
cited_by_count = author.get("cited_by_count", 0)
h_index = (author.get("summary_stats") or {}).get("h_index", 0)

works = openalex(
    "/works",
    {
        "filter": f"author.id:{author_id}",
        "sort": "publication_date:desc",
        "per_page": 1,
        "select": "display_name,publication_year,type",
    },
)["results"]

latest = works[0] if works else None


# ============================================================
# SVG helpers
# ============================================================

def txt(x, y, content, size, weight=400, fill="#24292f", anchor="start"):

    return f"""
    <text
        x="{x}"
        y="{y}"
        font-family="{FONT}"
        font-size="{size}"
        font-weight="{weight}"
        fill="{fill}"
        text-anchor="{anchor}"
    >{html.escape(str(content))}</text>
    """


def truncate(text, limit):

    text = " ".join(text.split())

    if len(text) <= limit:
        return text

    return text[: limit - 1].rstrip() + "…"


# ============================================================
# Build card
# ============================================================

parts = [
    f"""<svg
    xmlns="http://www.w3.org/2000/svg"
    width="{WIDTH}"
    height="{HEIGHT}"
    viewBox="0 0 {WIDTH} {HEIGHT}"
>

<rect
    x="0.5"
    y="0.5"
    width="{WIDTH - 1}"
    height="{HEIGHT - 1}"
    rx="6"
    fill="#ffffff"
    stroke="#d0d7de"
/>
""",
    txt(24, 36, "Research", 20, 600, "#0969da"),
    txt(24, 58, f"OpenAlex · ORCID {ORCID}", 11, 400, "#656d76"),
]

columns = [
    (62, works_count, "Works"),
    (170, cited_by_count, "Citations"),
    (278, h_index, "h-index"),
]

for x, value, label in columns:
    parts.append(txt(x, 108, value, 30, 600, "#24292f", "middle"))
    parts.append(txt(x, 130, label, 12, 400, "#656d76", "middle"))

parts.append(
    f'<line x1="24" y1="150" x2="{WIDTH - 24}" y2="150" stroke="#d0d7de" />'
)

if latest:

    kind = TYPE_LABELS.get(latest.get("type"), "Work")
    year = latest.get("publication_year") or ""

    parts.append(txt(24, 172, f"Latest {kind.lower()} · {year}", 11, 400, "#656d76"))
    parts.append(txt(24, 189, truncate(latest["display_name"], 46), 12, 600))

parts.append("</svg>\n")

(OUT / "research-metrics.svg").write_text("".join(parts))

(OUT / "research-metrics.json").write_text(
    json.dumps(
        {
            "orcid": ORCID,
            "openalex_id": author_id,
            "works": works_count,
            "citations": cited_by_count,
            "h_index": h_index,
            "latest": latest,
        },
        indent=2,
    )
    + "\n"
)

print(
    f"Works: {works_count} · Citations: {cited_by_count} · h-index: {h_index}"
)
