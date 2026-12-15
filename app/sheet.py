"""The sheet itself: page header and the bar that shows how much of the portfolio is analysed."""

from __future__ import annotations

import html
import math
from pathlib import Path
from urllib.parse import quote

import streamlit as st

from app.session import labels, source
from app.theme import PORTFOLIO
from radiografia.reporting import texts
from radiografia.reporting.formatting import format_percent


def page_setup(page: str) -> None:
    """What Streamlit has no option for: declare the page as Spanish (screen readers pick the
    voice from it) and start each page at the top instead of at the previous scroll position.

    Our own fixed script, no user data in it. The page name makes the script different on each
    page, so the browser runs it when the page changes and not on every rerun.
    """
    st.html(
        f"""<script data-page="{page}">
        document.documentElement.lang = "es";
        document.querySelector('[data-testid="stMain"]')?.scrollTo(0, 0);
        </script>""",
        unsafe_allow_javascript=True,
    )


def contour_svg(width: int = 560, height: int = 280, rings: int = 12) -> str:
    """Nested contour lines (every fifth one thicker, as on a topographic sheet). Decorative.

    A standalone SVG used as a CSS background image: st.html strips inline <svg>.
    """

    def point(radius: float, angle: float, k: int) -> tuple[float, float]:
        wobble = (
            0.17 * math.sin(2 * angle + 0.6 + 0.13 * k)
            + 0.08 * math.sin(3 * angle + 1.9 - 0.21 * k)
            + 0.05 * math.sin(5 * angle + 0.4 * k)
        )
        r = radius * (1 + wobble)
        return 0.64 * width + 1.35 * r * math.cos(angle), 0.6 * height + 0.8 * r * math.sin(angle)

    paths = []
    for k in range(rings):
        pts = [point(14 + 16 * k, 2 * math.pi * i / 48, k) for i in range(48)]
        n = len(pts)
        d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
        for i in range(n):  # closed Catmull-Rom spline as cubic Béziers
            p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            d.append(f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}")
        length = sum(math.dist(pts[i], pts[(i + 1) % n]) for i in range(n)) * 1.02
        index_line = k % 5 == 4
        paths.append(
            f'<path d="{" ".join(d)}" fill="none" '
            f'stroke="{PORTFOLIO if index_line else "#E3C3AE"}" '
            f'stroke-width="{1.4 if index_line else 0.8}" '
            f'opacity="{0.55 if index_line else 0.9}" '
            f'style="--len:{length:.0f};--delay:{0.05 * k:.2f}s"/>'
        )
    motion = (
        "@media (prefers-reduced-motion: no-preference) {"
        "path { stroke-dasharray: var(--len); stroke-dashoffset: var(--len);"
        " animation: survey 1.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;"
        " animation-delay: var(--delay); }"
        " @keyframes survey { to { stroke-dashoffset: 0; } } }"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
        f"<style>{motion}</style>{''.join(paths)}</svg>"
    )


def masthead() -> None:
    css = (Path(__file__).parent / "style.css").read_text(encoding="utf-8")
    contours = quote(contour_svg())
    contour_rule = (
        f'.sheet-head::before {{ background-image: url("data:image/svg+xml,{contours}"); }}'
    )
    st.html(f"<style>{css}\n{contour_rule}</style>")
    stamp = f'<p class="demo-stamp">{html.escape(texts.DEMO_STAMP)}</p>' if source().is_demo else ""
    st.html(
        f"""<header class="sheet-head">
        <div class="title"><h1>Radiografía <br>de cartera</h1>
        <p class="tagline">{html.escape(texts.APP_TAGLINE)}</p>{stamp}</div></header>"""
    )
    with st.container(key="disclaimer"):
        st.info(labels().disclaimer)


def survey_bar(covered: float) -> str:
    """Analysed part in solid ink, the rest hatched (unmapped land on a topographic sheet)."""
    done = max(0.0, min(1.0, covered)) * 100
    return (
        f'<div class="survey" role="img" aria-label="{format_percent(covered, 1)} analizado">'
        f'<div class="done" style="width:{done:.2f}%"></div><div class="gap"></div></div>'
    )
