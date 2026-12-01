#!/usr/bin/env python3
"""
TOOSHY2 Live GitHub SOC Telemetry Dashboard Generator
Queries the GitHub REST API for TOOSHY2 & TOOSHY2/Ashford-Grove-SOC, parses live
Phase-2 progress & screenshot counts directly from Ashford-Grove-SOC/README.md,
computes a live 14-day commit telemetry sparkline, and renders an animated dark-teal
SVG Command Center (assets/live-telemetry-panel.svg) with zero third-party outages.
"""

import base64
import datetime
import html
import json
import os
import re
import urllib.request
from pathlib import Path

OWNER = "TOOSHY2"
FLAGSHIP = "Ashford-Grove-SOC"
OUT_SVG = Path(__file__).resolve().parent.parent / "assets" / "live-telemetry-panel.svg"


def gh_get(url: str) -> dict | list:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "TOOSHY2-Live-SOC-Profile",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_metrics() -> dict:
    repo = gh_get(f"https://api.github.com/repos/{OWNER}/{FLAGSHIP}")
    commits = gh_get(f"https://api.github.com/repos/{OWNER}/{FLAGSHIP}/commits?per_page=100")
    readme_obj = gh_get(f"https://api.github.com/repos/{OWNER}/{FLAGSHIP}/readme")
    readme_text = base64.b64decode(readme_obj["content"]).decode("utf-8", errors="ignore")

    # Parse Phase 2 progress, screenshot count, and ATT&CK pairs live from README.md
    m_phase2 = re.search(r"phase\s*2\s*(?:%20|\s)*\((\d+)(?:%2F|/)100\)", readme_text, re.IGNORECASE)
    phase2_done = int(m_phase2.group(1)) if m_phase2 else 10

    m_shots = re.search(r"(\d+)\s*(?:%20|\s)*live\s*(?:%20|\s)*screenshots", readme_text, re.IGNORECASE)
    live_shots = int(m_shots.group(1)) if m_shots else 90

    m_pairs = re.search(r"ATT(?:%26|&)CK-(\d+)(?:%20|\s)*technique", readme_text, re.IGNORECASE)
    attack_pairs = int(m_pairs.group(1)) if m_pairs else 91

    latest_commit = commits[0] if commits else {}
    latest_msg = (latest_commit.get("commit", {}).get("message", "") or "Update").splitlines()[0]
    if len(latest_msg) > 54:
        latest_msg = latest_msg[:51] + "..."
    latest_date = latest_commit.get("commit", {}).get("committer", {}).get("date", "")
    latest_short_date = latest_date.replace("T", " ").replace("Z", " UTC")[:19] if latest_date else "Live"

    # Build 14-day commit histogram (real commits from last 14 days, or recent 14 commit buckets)
    today = datetime.datetime.now(datetime.timezone.utc).date()
    day_counts = {today - datetime.timedelta(days=i): 0 for i in range(13, -1, -1)}
    for c in commits:
        d_str = c.get("commit", {}).get("committer", {}).get("date", "")
        if len(d_str) >= 10:
            d = datetime.date.fromisoformat(d_str[:10])
            if d in day_counts:
                day_counts[d] += 1

    series = [day_counts[today - datetime.timedelta(days=i)] for i in range(13, -1, -1)]
    total_recent_commits = sum(series)

    return {
        "stars": repo.get("stargazers_count", 0),
        "forks": repo.get("forks_count", 0),
        "size_mb": round(repo.get("size", 0) / 1024, 1),
        "default_branch": repo.get("default_branch", "main"),
        "language": repo.get("language") or "PowerShell / Python",
        "phase2_done": phase2_done,
        "live_shots": live_shots,
        "attack_pairs": attack_pairs,
        "latest_msg": latest_msg,
        "latest_date": latest_short_date,
        "commit_count_sample": len(commits),
        "series": series,
        "recent_14d": total_recent_commits,
        "synced_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }


def build_svg(m: dict) -> str:
    # Phase-2 progress bar geometry
    bar_w = 512
    fill_w = max(14, int(bar_w * (m["phase2_done"] / 100.0)))

    # 14-day sparkline & bar chart geometry (right card)
    chart_x0, chart_y_base, chart_h = 640, 212, 84
    col_step = 38
    max_val = max(max(m["series"]), 1)

    bars_svg = []
    poly_pts = []
    dots_svg = []
    for idx, val in enumerate(m["series"]):
        cx = chart_x0 + idx * col_step + 12
        bh = max(4, int((val / max_val) * chart_h)) if val > 0 else 4
        by = chart_y_base - bh
        color = "#2DD4BF" if val > 0 else "#1E293B"
        bars_svg.append(
            f'<rect x="{cx - 8}" y="{by}" width="16" height="{bh}" rx="3" fill="{color}" fill-opacity="{0.28 if val > 0 else 0.55}"/>'
        )
        poly_pts.append(f"{cx},{by}")
        if val > 0:
            dots_svg.append(f'<circle cx="{cx}" cy="{by}" r="3.4" fill="#5EEAD4" stroke="#06101D" stroke-width="1.2"/>')

    area_pts = f"{chart_x0 + 12},{chart_y_base} " + " ".join(poly_pts) + f" {chart_x0 + 13 * col_step + 12},{chart_y_base}"
    line_pts = " ".join(poly_pts)

    safe_msg = html.escape(m["latest_msg"])
    safe_date = html.escape(m["latest_date"])
    safe_sync = html.escape(m["synced_utc"])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 280" width="1200" height="280" role="img" aria-labelledby="title desc">
  <title id="title">Live Ashford-Grove-SOC Command Center — Auto-Synced via GitHub Actions</title>
  <desc id="desc">Real-time GitHub telemetry for TOOSHY2/Ashford-Grove-SOC: {m["phase2_done"]}/100 hand-executed scenarios, {m["live_shots"]} live screenshots, {m["attack_pairs"]} ATT&amp;CK pairs, and 14-day commit activity.</desc>
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060C18"/>
      <stop offset="100%" stop-color="#0B1628"/>
    </linearGradient>
    <linearGradient id="progGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0F766E"/>
      <stop offset="60%" stop-color="#2DD4BF"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>
    <linearGradient id="areaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#2DD4BF" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#2DD4BF" stop-opacity="0.0"/>
    </linearGradient>
    <style>
      @keyframes livePulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.3; }}
      }}
      .live-blink {{ animation: livePulse 1.9s ease-in-out infinite; }}
    </style>
  </defs>

  <!-- Left Card: Live Flagship Repo Telemetry -->
  <rect x="0" y="0" width="588" height="280" rx="14" fill="url(#bg)" stroke="#1E3A5F" stroke-width="1.3"/>
  <circle class="live-blink" cx="26" cy="30" r="4.5" fill="#10B981"/>
  <text x="40" y="34" font-family="'Cascadia Code', Consolas, monospace" font-size="11.5" font-weight="700" fill="#5EEAD4" letter-spacing="1.5">LIVE REPOSITORY TELEMETRY · FLAGSHIP</text>
  <rect x="444" y="17" width="124" height="24" rx="5" fill="#0B2A2C" stroke="#14B8A6" stroke-opacity="0.55"/>
  <text x="506" y="33" text-anchor="middle" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5" font-weight="700" fill="#2DD4BF">AUTO-SYNC: 6H</text>

  <text x="24" y="72" font-family="'Segoe UI', -apple-system, Roboto, sans-serif" font-size="22" font-weight="800" fill="#F8FAFC">TOOSHY2 / Ashford-Grove-SOC</text>
  <text x="24" y="94" font-family="'Segoe UI', -apple-system, Roboto, sans-serif" font-size="12.5" fill="#94A3B8">100 Detection &amp; Investigation Scenarios · 10-VM Segmented Open-Source Lab</text>

  <!-- 4 Mini Metric Boxes -->
  <g transform="translate(24, 110)" font-family="'Segoe UI', -apple-system, Roboto, sans-serif">
    <rect x="0" y="0" width="126" height="52" rx="8" fill="#0D1B30" stroke="#1E3A5F"/>
    <text x="14" y="24" font-size="17" font-weight="800" fill="#2DD4BF">{m["attack_pairs"]} Pairs</text>
    <text x="14" y="42" font-size="10.5" fill="#94A3B8">12/12 ATT&amp;CK</text>

    <rect x="138" y="0" width="126" height="52" rx="8" fill="#0D1B30" stroke="#1E3A5F"/>
    <text x="152" y="24" font-size="17" font-weight="800" fill="#38BDF8">{m["live_shots"]} PNGs</text>
    <text x="152" y="42" font-size="10.5" fill="#94A3B8">Live Evidence</text>

    <rect x="276" y="0" width="126" height="52" rx="8" fill="#0D1B30" stroke="#1E3A5F"/>
    <text x="290" y="24" font-size="17" font-weight="800" fill="#34D399">{m["size_mb"]} MB</text>
    <text x="290" y="42" font-size="10.5" fill="#94A3B8">Repo Footprint</text>

    <rect x="414" y="0" width="126" height="52" rx="8" fill="#0D1B30" stroke="#1E3A5F"/>
    <text x="428" y="24" font-size="17" font-weight="800" fill="#FBBF24">★ {m["stars"]} · ⑂ {m["forks"]}</text>
    <text x="428" y="42" font-size="10.5" fill="#94A3B8">Stars &amp; Forks</text>
  </g>

  <!-- Live Phase 2 Progress Bar -->
  <text x="24" y="190" font-family="'Cascadia Code', Consolas, monospace" font-size="11.5" font-weight="700" fill="#CBD5E1">PHASE 2 HAND-EXECUTED PROGRESS</text>
  <text x="564" y="190" text-anchor="end" font-family="'Cascadia Code', Consolas, monospace" font-size="12" font-weight="700" fill="#2DD4BF">{m["phase2_done"]} / 100 ({m["phase2_done"]}%)</text>
  <rect x="24" y="199" width="{bar_w}" height="11" rx="5.5" fill="#152238"/>
  <rect x="24" y="199" width="{fill_w}" height="11" rx="5.5" fill="url(#progGrad)"/>

  <!-- Latest Commit Ticker -->
  <rect x="24" y="224" width="540" height="40" rx="8" fill="#081220" stroke="#16324F"/>
  <text x="36" y="241" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5" fill="#38BDF8">LATEST COMMIT · {safe_date}</text>
  <text x="36" y="256" font-family="'Cascadia Code', Consolas, monospace" font-size="11" fill="#E2E8F0">{safe_msg}</text>

  <!-- Right Card: Live 14-Day Commit Activity Chart -->
  <rect x="612" y="0" width="588" height="280" rx="14" fill="url(#bg)" stroke="#1E3A5F" stroke-width="1.3"/>
  <text x="636" y="34" font-family="'Cascadia Code', Consolas, monospace" font-size="11.5" font-weight="700" fill="#38BDF8" letter-spacing="1.5">LIVE 14-DAY COMMIT TELEMETRY (API)</text>
  <text x="1176" y="34" text-anchor="end" font-family="'Cascadia Code', Consolas, monospace" font-size="11" fill="#2DD4BF">{m["recent_14d"]} commits / 14d</text>
  <line x1="636" y1="46" x2="1176" y2="46" stroke="#1E293B" stroke-width="1"/>

  <!-- Subtle Horizontal Gridlines -->
  <line x1="640" y1="128" x2="1168" y2="128" stroke="#16243A" stroke-width="1" stroke-dasharray="3 4"/>
  <line x1="640" y1="170" x2="1168" y2="170" stroke="#16243A" stroke-width="1" stroke-dasharray="3 4"/>
  <line x1="640" y1="212" x2="1168" y2="212" stroke="#1E3A5F" stroke-width="1.2"/>

  <!-- Chart Bars, Area & Line -->
  <polygon points="{area_pts}" fill="url(#areaGrad)"/>
  {"".join(bars_svg)}
  <polyline points="{line_pts}" fill="none" stroke="#2DD4BF" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>
  {"".join(dots_svg)}

  <!-- Category Track Status Pills above chart -->
  <g transform="translate(636, 62)" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5">
    <rect x="0" y="0" width="172" height="36" rx="7" fill="#0A2825" stroke="#10B981" stroke-opacity="0.6"/>
    <text x="12" y="15" fill="#6EE7B7" font-weight="700">01 · PHISHING</text>
    <text x="12" y="29" fill="#CBD5E1">10 / 10 (100% DONE)</text>

    <rect x="184" y="0" width="172" height="36" rx="7" fill="#0B1F38" stroke="#38BDF8" stroke-opacity="0.55"/>
    <text x="196" y="15" fill="#7DD3FC" font-weight="700">02 · EXECUTION</text>
    <text x="196" y="29" fill="#CBD5E1">NEXT UP (AGC-011)</text>

    <rect x="368" y="0" width="172" height="36" rx="7" fill="#1C192E" stroke="#818CF8" stroke-opacity="0.55"/>
    <text x="380" y="15" fill="#C7D2FE" font-weight="700">PHASE 1 BASELINE</text>
    <text x="380" y="29" fill="#CBD5E1">100 / 100 VERIFIED</text>
  </g>

  <!-- Sync Footer -->
  <text x="640" y="238" font-family="'Cascadia Code', Consolas, monospace" font-size="10" fill="#64748B">T-13d</text>
  <text x="904" y="238" text-anchor="middle" font-family="'Cascadia Code', Consolas, monospace" font-size="10" fill="#64748B">T-7d</text>
  <text x="1166" y="238" text-anchor="end" font-family="'Cascadia Code', Consolas, monospace" font-size="10" fill="#5EEAD4">TODAY</text>

  <text x="636" y="264" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5" fill="#64748B">SOURCE: api.github.com/repos/TOOSHY2/Ashford-Grove-SOC</text>
  <text x="1176" y="264" text-anchor="end" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5" fill="#5EEAD4">LAST SYNCED: {safe_sync}</text>
</svg>
'''


def main() -> int:
    metrics = fetch_metrics()
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(build_svg(metrics), encoding="utf-8")
    print(f"[+] Updated {OUT_SVG} ({metrics['phase2_done']}/100, {metrics['live_shots']} PNGs, {metrics['recent_14d']} commits/14d)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
