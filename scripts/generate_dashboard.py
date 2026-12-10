#!/usr/bin/env python3
"""Generate an animated, auto-updating GitHub Profile SVG Dashboard for AM-mirzanejad."""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

USERNAME = "AM-mirzanejad"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = Path("assets/ai-dashboard.svg")

LANG_COLORS = {
    "Python": "#38BDF8",
    "TypeScript": "#3B82F6",
    "Jupyter Notebook": "#F59E0B",
    "TeX": "#10B981",
    "JavaScript": "#FACC15",
    "HTML": "#FB7185",
    "CSS": "#A78BFA",
}


def gh_get(url: str) -> object:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "am-profile-dashboard-generator",
            **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")

    public_repos = int(user.get("public_repos", 0))
    followers = int(user.get("followers", 0))
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)

    lang_bytes: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        langs_url = repo.get("languages_url")
        if not langs_url:
            continue
        try:
            langs = gh_get(langs_url)
            for lang, count in langs.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + int(count)
        except Exception:
            pass

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]

    tehran_tz = timezone(timedelta(hours=3, minutes=30))
    now_str = datetime.now(tehran_tz).strftime("%Y-%m-%d %H:%M IRST")

    bar_width = 760
    bar_x = 40
    bar_y = 212
    curr_x = float(bar_x)
    bar_segments = []
    legend_items = []

    for idx, (lang, bcount) in enumerate(top_langs):
        pct = (bcount / total_bytes) * 100
        seg_w = max(8.0, (bcount / total_bytes) * bar_width)
        if idx == len(top_langs) - 1:
            seg_w = max(8.0, (bar_x + bar_width) - curr_x)
        color = LANG_COLORS.get(lang, "#94A3B8")
        bar_segments.append(
            f'<rect x="{curr_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="14" fill="{color}" class="bar-seg" style="animation-delay:{idx * 0.12:.2f}s"/>'
        )
        lx = 40 + (idx % 3) * 255
        ly = 252 + (idx // 3) * 24
        legend_items.append(
            f'<g transform="translate({lx},{ly})">'
            f'<circle cx="6" cy="6" r="5" fill="{color}"/>'
            f'<text x="18" y="10" fill="#E2E8F0" font-size="12" font-weight="600">{lang}</text>'
            f'<text x="165" y="10" fill="#94A3B8" font-size="12" text-anchor="end">{pct:.1f}%</text>'
            f'</g>'
        )
        curr_x += seg_w

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="315" viewBox="0 0 840 315" fill="none">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="840" y2="315" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#061021"/>
      <stop offset="55%" stop-color="#0B1E3B"/>
      <stop offset="100%" stop-color="#132D58"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="50%" stop-color="#0EA5E9"/>
      <stop offset="100%" stop-color="#F59E0B"/>
    </linearGradient>
    <clipPath id="barClip">
      <rect x="40" y="212" width="760" height="14" rx="7"/>
    </clipPath>
  </defs>

  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
    .pulse {{ animation: pulseAnim 2.2s ease-in-out infinite; transform-origin: 48px 36px; }}
    .bar-seg {{ animation: slideIn 0.9s cubic-bezier(0.22, 1, 0.36, 1) both; }}
    .card {{ transition: opacity 0.3s; }}
    @keyframes pulseAnim {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.45; transform: scale(1.35); }}
    }}
    @keyframes slideIn {{
      from {{ opacity: 0; transform: scaleX(0.2); }}
      to {{ opacity: 1; transform: scaleX(1); }}
    }}
  </style>

  <!-- Card Background -->
  <rect width="840" height="315" rx="18" fill="url(#bg)" stroke="#1E3A8A" stroke-width="1.5"/>
  <rect x="0" y="0" width="840" height="4" rx="2" fill="url(#accent)"/>

  <!-- Header -->
  <circle cx="48" cy="36" r="5" fill="#22C55E" class="pulse"/>
  <text x="64" y="41" fill="#F8FAFC" font-size="16" font-weight="700">Live GitHub Engineering Telemetry</text>
  <text x="800" y="41" fill="#94A3B8" font-size="11.5" text-anchor="end">Auto-updated: {now_str}</text>

  <!-- 4 KPI Cards -->
  <g class="card">
    <rect x="40" y="68" width="175" height="92" rx="12" fill="#0F294A" stroke="#1E40AF" stroke-width="1"/>
    <text x="56" y="94" fill="#94A3B8" font-size="11.5" font-weight="600">PUBLIC REPOSITORIES</text>
    <text x="56" y="132" fill="#38BDF8" font-size="30" font-weight="800">{public_repos}</text>
    <text x="56" y="149" fill="#CBD5E1" font-size="11">Open-source &amp; ML</text>
  </g>

  <g class="card">
    <rect x="235" y="68" width="175" height="92" rx="12" fill="#0F294A" stroke="#1E40AF" stroke-width="1"/>
    <text x="251" y="94" fill="#94A3B8" font-size="11.5" font-weight="600">TOTAL STARS</text>
    <text x="251" y="132" fill="#FBBF24" font-size="30" font-weight="800">{total_stars}</text>
    <text x="251" y="149" fill="#CBD5E1" font-size="11">Across ML &amp; Web</text>
  </g>

  <g class="card">
    <rect x="430" y="68" width="175" height="92" rx="12" fill="#0F294A" stroke="#1E40AF" stroke-width="1"/>
    <text x="446" y="94" fill="#94A3B8" font-size="11.5" font-weight="600">FOLLOWERS</text>
    <text x="446" y="132" fill="#34D399" font-size="30" font-weight="800">{followers}</text>
    <text x="446" y="149" fill="#CBD5E1" font-size="11">GitHub Community</text>
  </g>

  <g class="card">
    <rect x="625" y="68" width="175" height="92" rx="12" fill="#0F294A" stroke="#0EA5E9" stroke-width="1.2"/>
    <text x="641" y="94" fill="#38BDF8" font-size="11.5" font-weight="700">FLAGSHIP PROJECT</text>
    <text x="641" y="124" fill="#F8FAFC" font-size="17" font-weight="800">Tehran Thesis</text>
    <text x="641" y="146" fill="#CBD5E1" font-size="11">29 UT Faculties • Live A4</text>
  </g>

  <!-- Language Distribution -->
  <text x="40" y="196" fill="#E2E8F0" font-size="13" font-weight="700">Most Used Languages (Live Codebase Breakdown)</text>
  <rect x="40" y="212" width="760" height="14" rx="7" fill="#1E293B"/>
  <g clip-path="url(#barClip)">
    {"".join(bar_segments)}
  </g>

  <!-- Legend -->
  {"".join(legend_items)}
</svg>
'''

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUT_PATH} ({public_repos} repos, {total_stars} stars, {len(top_langs)} langs)")


if __name__ == "__main__":
    main()
