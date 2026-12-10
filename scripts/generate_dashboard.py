#!/usr/bin/env python3
"""Generate animated, auto-updating GitHub Profile SVGs for AM-mirzanejad:
1. assets/ai-dashboard.svg   - Live KPI & animated language breakdown
2. assets/ai-terminal.svg    - Animated macOS AI Neofetch terminal
3. assets/skill-radar.svg    - Animated AI Skill Radar + Live Activity Feed
"""

from __future__ import annotations

import html
import json
import math
import os
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

USERNAME = "AM-mirzanejad"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS_DIR = Path("assets")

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


def generate_dashboard(
    public_repos: int,
    total_stars: int,
    followers: int,
    top_langs: list[tuple[str, int]],
    total_bytes: int,
    now_str: str,
) -> None:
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
            f'<text x="18" y="10" fill="#E2E8F0" font-size="12" font-weight="600">{html.escape(lang)}</text>'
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
    @keyframes pulseAnim {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.45; transform: scale(1.35); }}
    }}
    @keyframes slideIn {{
      from {{ opacity: 0; transform: scaleX(0.2); }}
      to {{ opacity: 1; transform: scaleX(1); }}
    }}
  </style>

  <rect width="840" height="315" rx="18" fill="url(#bg)" stroke="#1E3A8A" stroke-width="1.5"/>
  <rect x="0" y="0" width="840" height="4" rx="2" fill="url(#accent)"/>

  <circle cx="48" cy="36" r="5" fill="#22C55E" class="pulse"/>
  <text x="64" y="41" fill="#F8FAFC" font-size="16" font-weight="700">Live GitHub Engineering Telemetry</text>
  <text x="800" y="41" fill="#94A3B8" font-size="11.5" text-anchor="end">Auto-updated: {now_str}</text>

  <g>
    <rect x="40" y="68" width="175" height="92" rx="12" fill="#0F294A" stroke="#1E40AF" stroke-width="1"/>
    <text x="56" y="94" fill="#94A3B8" font-size="11.5" font-weight="600">PUBLIC REPOSITORIES</text>
    <text x="56" y="132" fill="#38BDF8" font-size="30" font-weight="800">{public_repos}</text>
    <text x="56" y="149" fill="#CBD5E1" font-size="11">Open-source &amp; ML</text>
  </g>

  <g>
    <rect x="235" y="68" width="175" height="92" rx="12" fill="#0F294A" stroke="#1E40AF" stroke-width="1"/>
    <text x="251" y="94" fill="#94A3B8" font-size="11.5" font-weight="600">TOTAL STARS</text>
    <text x="251" y="132" fill="#FBBF24" font-size="30" font-weight="800">{total_stars}</text>
    <text x="251" y="149" fill="#CBD5E1" font-size="11">Across ML &amp; Web</text>
  </g>

  <g>
    <rect x="430" y="68" width="175" height="92" rx="12" fill="#0F294A" stroke="#1E40AF" stroke-width="1"/>
    <text x="446" y="94" fill="#94A3B8" font-size="11.5" font-weight="600">FOLLOWERS</text>
    <text x="446" y="132" fill="#34D399" font-size="30" font-weight="800">{followers}</text>
    <text x="446" y="149" fill="#CBD5E1" font-size="11">GitHub Community</text>
  </g>

  <g>
    <rect x="625" y="68" width="175" height="92" rx="12" fill="#0F294A" stroke="#0EA5E9" stroke-width="1.2"/>
    <text x="641" y="94" fill="#38BDF8" font-size="11.5" font-weight="700">FLAGSHIP PROJECT</text>
    <text x="641" y="124" fill="#F8FAFC" font-size="17" font-weight="800">Tehran Thesis</text>
    <text x="641" y="146" fill="#CBD5E1" font-size="11">29 UT Faculties • Live A4</text>
  </g>

  <text x="40" y="196" fill="#E2E8F0" font-size="13" font-weight="700">Most Used Languages (Live Codebase Breakdown)</text>
  <rect x="40" y="212" width="760" height="14" rx="7" fill="#1E293B"/>
  <g clip-path="url(#barClip)">
    {"".join(bar_segments)}
  </g>

  {"".join(legend_items)}
</svg>
'''
    (ASSETS_DIR / "ai-dashboard.svg").write_text(svg, encoding="utf-8")


def generate_terminal(public_repos: int, total_stars: int, latest_repo: str, now_str: str) -> None:
    safe_repo = html.escape(latest_repo)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="520" height="275" viewBox="0 0 520 275" fill="none">
  <defs>
    <linearGradient id="tbg" x1="0" y1="0" x2="520" y2="275" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#050B16"/>
      <stop offset="100%" stop-color="#0C1C36"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font-family: "JetBrains Mono", "Fira Code", Consolas, monospace; }}
    .cursor {{ animation: blink 1s step-end infinite; }}
    @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
  </style>

  <rect width="520" height="275" rx="14" fill="url(#tbg)" stroke="#1E3A8A" stroke-width="1.5"/>
  <!-- macOS Title Bar -->
  <rect width="520" height="32" rx="14" fill="#0F294A"/>
  <rect y="18" width="520" height="14" fill="#0F294A"/>
  <circle cx="20" cy="16" r="5.5" fill="#EF4444"/>
  <circle cx="38" cy="16" r="5.5" fill="#F59E0B"/>
  <circle cx="56" cy="16" r="5.5" fill="#22C55E"/>
  <text x="260" y="20" fill="#94A3B8" font-size="11.5" text-anchor="middle">amirhosein@tehran-ai: ~ (zsh)</text>

  <!-- Terminal Body -->
  <text x="20" y="60" fill="#34D399" font-size="12.5" font-weight="700">$ neofetch --ai-engineer</text>

  <text x="20" y="88" fill="#38BDF8" font-size="12" font-weight="700">USER:</text>
  <text x="125" y="88" fill="#F8FAFC" font-size="12">Amirhosein Mirzanejad (AM-mirzanejad)</text>

  <text x="20" y="110" fill="#38BDF8" font-size="12" font-weight="700">BASE:</text>
  <text x="125" y="110" fill="#E2E8F0" font-size="12">Tehran, Iran • Shamsipour Univ (SW Eng)</text>

  <text x="20" y="132" fill="#38BDF8" font-size="12" font-weight="700">CORE:</text>
  <text x="125" y="132" fill="#FBBF24" font-size="12">Python • PyTorch • TensorFlow • TypeScript</text>

  <text x="20" y="154" fill="#38BDF8" font-size="12" font-weight="700">FLAGSHIP:</text>
  <text x="125" y="154" fill="#34D399" font-size="12">Tehran Thesis (29 UT Faculties, A4 Studio)</text>

  <text x="20" y="176" fill="#38BDF8" font-size="12" font-weight="700">TELEMETRY:</text>
  <text x="125" y="176" fill="#E2E8F0" font-size="12">{public_repos} Repos • {total_stars} Stars • Active: {safe_repo}</text>

  <text x="20" y="198" fill="#38BDF8" font-size="12" font-weight="700">SYNCED:</text>
  <text x="125" y="198" fill="#94A3B8" font-size="12">{now_str}</text>

  <line x1="20" y1="216" x2="500" y2="216" stroke="#1E3A8A" stroke-width="1" stroke-dasharray="4 4"/>

  <text x="20" y="242" fill="#34D399" font-size="12.5" font-weight="700">$ python train.py --status="always_learning"</text>
  <rect x="388" y="230" width="8" height="15" fill="#38BDF8" class="cursor"/>
</svg>
'''
    (ASSETS_DIR / "ai-terminal.svg").write_text(svg, encoding="utf-8")


def generate_skill_radar(events: list[dict], now_str: str) -> None:
    cx, cy, r_max = 175, 168, 92
    skills = [
        ("Machine Learning", 0.94),
        ("Python & Data", 0.96),
        ("Deep Learning", 0.88),
        ("TypeScript / Web", 0.90),
        ("LaTeX / Research", 0.92),
        ("Computer Vision", 0.82),
    ]

    rings = []
    for scale in (0.33, 0.66, 1.0):
        pts = []
        for i in range(6):
            ang = math.radians(-90 + i * 60)
            px = cx + r_max * scale * math.cos(ang)
            py = cy + r_max * scale * math.sin(ang)
            pts.append(f"{px:.1f},{py:.1f}")
        rings.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="#1E3A8A" stroke-width="1"/>')

    axes = []
    skill_pts = []
    vertex_dots = []
    labels = []

    for i, (name, val) in enumerate(skills):
        ang = math.radians(-90 + i * 60)
        ax = cx + r_max * math.cos(ang)
        ay = cy + r_max * math.sin(ang)
        axes.append(f'<line x1="{cx}" y1="{cy}" x2="{ax:.1f}" y2="{ay:.1f}" stroke="#1E3A8A" stroke-width="1"/>')

        sx = cx + r_max * val * math.cos(ang)
        sy = cy + r_max * val * math.sin(ang)
        skill_pts.append(f"{sx:.1f},{sy:.1f}")
        vertex_dots.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="4" fill="#38BDF8">'
            f'<animate attributeName="r" values="3.5;5.5;3.5" dur="2.2s" begin="{i*0.3:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

        lx = cx + (r_max + 22) * math.cos(ang)
        ly = cy + (r_max + 18) * math.sin(ang)
        anchor = "middle"
        if math.cos(ang) > 0.25:
            anchor = "start"
        elif math.cos(ang) < -0.25:
            anchor = "end"
        labels.append(
            f'<text x="{lx:.1f}" y="{ly + 4:.1f}" fill="#CBD5E1" font-size="10.5" font-weight="600" text-anchor="{anchor}">{html.escape(name)}</text>'
        )

    # Extract recent commits directly from recently pushed repos
    feed_rows = []
    for ev in events[:5]:
        repo_name = ev.get("repo", "")
        msg = ev.get("message", "Updated repository").splitlines()[0]
        label = f"⚡ {repo_name}: {msg[:38]}"
        y_pos = 88 + len(feed_rows) * 38
        feed_rows.append(
            f'<rect x="380" y="{y_pos - 18}" width="420" height="30" rx="8" fill="#0F294A" stroke="#1E40AF" stroke-width="1"/>'
            f'<text x="394" y="{y_pos + 1}" fill="#E2E8F0" font-size="11.5">{html.escape(label)}</text>'
        )

    if not feed_rows:
        feed_rows.append(
            '<rect x="380" y="70" width="420" height="30" rx="8" fill="#0F294A" stroke="#1E40AF" stroke-width="1"/>'
            '<text x="394" y="89" fill="#E2E8F0" font-size="11.5">⚡ Active in university-of-tehran-thesis-generator</text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="305" viewBox="0 0 840 305" fill="none">
  <defs>
    <linearGradient id="rbg" x1="0" y1="0" x2="840" y2="305" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#061021"/>
      <stop offset="100%" stop-color="#0F294A"/>
    </linearGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
  </style>

  <rect width="840" height="305" rx="18" fill="url(#rbg)" stroke="#1E3A8A" stroke-width="1.5"/>

  <!-- Left: Animated AI Skill Radar -->
  <text x="175" y="34" fill="#38BDF8" font-size="13.5" font-weight="700" text-anchor="middle">AI ENGINEERING SKILL RADAR</text>
  {"".join(rings)}
  {"".join(axes)}

  <!-- Rotating Radar Scanner Wedge -->
  <g transform="translate({cx},{cy})">
    <path d="M 0,0 L 0,-92 A 92,92 0 0,1 65,-65 Z" fill="url(#sweep)">
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="5s" repeatCount="indefinite"/>
    </path>
  </g>

  <polygon points="{" ".join(skill_pts)}" fill="#0EA5E9" fill-opacity="0.28" stroke="#38BDF8" stroke-width="2"/>
  {"".join(vertex_dots)}
  {"".join(labels)}

  <!-- Divider -->
  <line x1="355" y1="24" x2="355" y2="281" stroke="#1E3A8A" stroke-width="1"/>

  <!-- Right: Live GitHub Activity Feed -->
  <text x="380" y="34" fill="#F8FAFC" font-size="14" font-weight="700">LIVE RECENT COMMITS &amp; ACTIVITY</text>
  <text x="800" y="34" fill="#94A3B8" font-size="10.5" text-anchor="end">{now_str}</text>
  {"".join(feed_rows)}
</svg>
'''
    (ASSETS_DIR / "skill-radar.svg").write_text(svg, encoding="utf-8")


def generate_commit_wave(commits_list: list[dict], now_str: str) -> None:
    tehran_tz = timezone(timedelta(hours=3, minutes=30))
    today = datetime.now(tehran_tz).date()
    days = [today - timedelta(days=13 - i) for i in range(14)]
    counts = {d: 0 for d in days}

    for c in commits_list:
        created = c.get("date", "")
        if not created:
            continue
        try:
            dt = datetime.fromisoformat(created.replace("Z", "+00:00")).astimezone(tehran_tz).date()
            if dt in counts:
                counts[dt] += 1
        except Exception:
            pass

    vals = [counts[d] for d in days]
    max_val = max(vals) or 1
    w, h = 840, 210
    pad_l, pad_r, pad_t, pad_b = 46, 36, 56, 40
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    pts = []
    dots = []
    x_labels = []
    for i, d in enumerate(days):
        px = pad_l + (i / 13) * plot_w
        py = pad_t + plot_h - (vals[i] / max_val) * (plot_h - 10)
        pts.append((px, py))
        if vals[i] > 0:
            dots.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="#38BDF8">'
                f'<animate attributeName="r" values="3.5;5.5;3.5" dur="2.2s" begin="{i*0.15:.2f}s" repeatCount="indefinite"/>'
                f'</circle>'
            )
        else:
            dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.5" fill="#1E3A8A"/>')
        if i % 2 == 0 or i == 13:
            x_labels.append(
                f'<text x="{px:.1f}" y="{h - 14}" fill="#94A3B8" font-size="10.5" text-anchor="middle">{d.strftime("%b %d")}</text>'
            )

    line_d = "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    area_d = f"{line_d} L {pts[-1][0]:.1f},{pad_t + plot_h:.1f} L {pts[0][0]:.1f},{pad_t + plot_h:.1f} Z"
    total_recent = sum(vals)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  <defs>
    <linearGradient id="wbg" x1="0" y1="0" x2="{w}" y2="{h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#061021"/>
      <stop offset="100%" stop-color="#0F294A"/>
    </linearGradient>
    <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0EA5E9" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#0EA5E9" stop-opacity="0.02"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
  </style>

  <rect width="{w}" height="{h}" rx="18" fill="url(#wbg)" stroke="#1E3A8A" stroke-width="1.5"/>
  <text x="40" y="34" fill="#F8FAFC" font-size="14" font-weight="700">14-Day Commit Pulse Waveform (Live GitHub Events)</text>
  <text x="800" y="34" fill="#38BDF8" font-size="12" font-weight="700" text-anchor="end">{total_recent} recent commits • {now_str}</text>

  <line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{w - pad_r}" y2="{pad_t + plot_h}" stroke="#1E3A8A" stroke-width="1"/>
  <path d="{area_d}" fill="url(#areaGrad)"/>
  <path d="{line_d}" fill="none" stroke="#38BDF8" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>

  {"".join(dots)}
  {"".join(x_labels)}
</svg>
'''
    (ASSETS_DIR / "commit-wave.svg").write_text(svg, encoding="utf-8")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed&type=owner")

    public_repos = int(user.get("public_repos", 0))
    followers = int(user.get("followers", 0))
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    latest_repo = repos[0].get("name", "university-of-tehran-thesis-generator") if repos else "Tehran-Thesis"

    # Fetch real recent commits across top 6 recently pushed repos (last 14 days)
    since_iso = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y-%m-%dT%H:%M:%SZ")
    recent_commits: list[dict] = []
    for repo in repos[:6]:
        rname = repo.get("name")
        if not rname:
            continue
        try:
            commits_data = gh_get(
                f"https://api.github.com/repos/{USERNAME}/{rname}/commits?since={since_iso}&per_page=30"
            )
            if isinstance(commits_data, list):
                for c in commits_data:
                    commit_obj = c.get("commit", {}) or {}
                    cdate = ((commit_obj.get("author") or {}).get("date")) or ""
                    cmsg = commit_obj.get("message", "Updated")
                    recent_commits.append({"repo": rname, "date": cdate, "message": cmsg})
        except Exception:
            pass
    recent_commits.sort(key=lambda x: x.get("date", ""), reverse=True)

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

    generate_dashboard(public_repos, total_stars, followers, top_langs, total_bytes, now_str)
    generate_terminal(public_repos, total_stars, latest_repo, now_str)
    generate_skill_radar(recent_commits, now_str)
    generate_commit_wave(recent_commits, now_str)

    # Validate every generated SVG is well-formed XML so GitHub Camo never rejects it
    for svg_file in ASSETS_DIR.glob("*.svg"):
        ET.parse(svg_file)

    print(f"Generated & validated all 4 SVGs ({public_repos} repos, {total_stars} stars, {len(recent_commits)} recent commits)")


if __name__ == "__main__":
    main()
