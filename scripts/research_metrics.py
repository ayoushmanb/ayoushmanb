"""Draw a research metrics card (papers, software, citations, h-index) from OpenAlex.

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

# OpenAlex work types counted as papers
PAPER_TYPES = [
    "article",
    "preprint",
    "review",
    "letter",
    "book-chapter",
    "book",
]

# OpenAlex work types counted as software. CRAN packages such as
# ggkodom arrive through DataCite and are typed "dataset".
SOFTWARE_TYPES = [
    "software",
    "dataset",
]

FONT = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"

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

def count_works(types):

    return openalex(
        "/works",
        {
            "filter": f"author.id:{author_id},type:{'|'.join(types)}",
            "per_page": 1,
            "select": "id",
        },
    )["meta"]["count"]


paper_count = count_works(PAPER_TYPES)
software_count = count_works(SOFTWARE_TYPES)

cited_by_count = author.get("cited_by_count", 0)
h_index = (author.get("summary_stats") or {}).get("h_index", 0)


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
    (paper_count, "Papers"),
    (software_count, "Software"),
    (cited_by_count, "Citations"),
    (h_index, "h-index"),
]

# Spread the columns evenly between the 24px side margins
column_width = (WIDTH - 48) / len(columns)

for index, (value, label) in enumerate(columns):
    x = round(24 + column_width * (index + 0.5), 1)
    parts.append(txt(x, 130, value, 32, 600, "#24292f", "middle"))
    parts.append(txt(x, 156, label, 13, 400, "#656d76", "middle"))

parts.append("</svg>\n")

(OUT / "research-metrics.svg").write_text("".join(parts))

(OUT / "research-metrics.json").write_text(
    json.dumps(
        {
            "orcid": ORCID,
            "openalex_id": author_id,
            "papers": paper_count,
            "software": software_count,
            "citations": cited_by_count,
            "h_index": h_index,
        },
        indent=2,
    )
    + "\n"
)

print(
    f"Papers: {paper_count} · Software: {software_count} · Citations: {cited_by_count} · h-index: {h_index}"
)
