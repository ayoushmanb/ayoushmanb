"""Shared colors and bar drawing for the language cards.

Each language keeps one fixed color, so it looks the same in both
cards and does not change when the ranking changes. The colors are a
colorblind-checked categorical palette; the first three (blue, orange,
aqua) stay distinguishable from one another in every pairing.
"""

NEUTRAL = "#8c959f"

LANGUAGE_PALETTE = {
    "R": "#257de0",            # blue
    "MATLAB": "#f47230",       # orange
    "Python": "#00b894",       # aqua
    "C++": "#f2a600",          # yellow
    "Julia": "#ee7fac",        # magenta
    "C": "#008a17",            # green
    "Shell": "#6a4ce2",        # violet
    "JavaScript": "#ec4647",   # red
}


def color_for(language):

    return LANGUAGE_PALETTE.get(language, NEUTRAL)


def stacked_bar(segments, total, x, y, width, height=12, gap=2, radius=4):
    """Draw a stacked bar with rounded outer ends and white gaps.

    segments: list of (language, count) in display order.
    """

    if total <= 0 or not segments:
        return ""

    parts = [
        f"""
        <defs>
            <clipPath id="bar-clip">
                <rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" />
            </clipPath>
        </defs>
        <g clip-path="url(#bar-clip)">
        """
    ]

    position = x
    last = len(segments) - 1

    for index, (language, count) in enumerate(segments):

        segment_width = width * count / total

        # Leave a white gap after every segment but the last;
        # keep even tiny segments visible
        drawn = segment_width - (gap if index < last else 0)
        drawn = max(drawn, 1.5)

        parts.append(
            f"""
            <rect
                x="{position:.2f}"
                y="{y}"
                width="{drawn:.2f}"
                height="{height}"
                fill="{color_for(language)}"
            />
            """
        )

        position += segment_width

    parts.append("</g>")

    return "".join(parts)
