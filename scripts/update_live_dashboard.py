#!/usr/bin/env python3
"""
TOOSHY2 Live GitHub SOC Telemetry & Contribution Pulse Generator
Queries the GitHub API for TOOSHY2 & TOOSHY2/Ashford-Grove-SOC and renders:
  1. assets/live-telemetry-panel.svg   (Live Flagship Command Center)
  2. assets/contribution-pulse.svg     (Executive Dark-Teal Contribution Matrix & Pulse — No Snake)
  3. Syncs the live proof counter inside assets/profile-banner.svg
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
ROOT = Path(__file__).resolve().parent.parent
OUT_SVG = ROOT / "assets" / "live-telemetry-panel.svg"
PULSE_SVG = ROOT / "assets" / "contribution-pulse.svg"
BANNER_SVG = ROOT / "assets" / "profile-banner.svg"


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


def gh_graphql(query: str, variables: dict) -> dict | None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        return None
    body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "TOOSHY2-Live-SOC-Profile",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def compute_active_track(phase2_done: int) -> tuple[str, str, str]:
    if phase2_done <= 10:
        return ("02 · EXECUTION", "NEXT UP (AGC-011)", "#38BDF8")
    if phase2_done < 18:
        return ("02 · EXECUTION", f"{phase2_done - 10} / 8 LIVE (ACTIVE)", "#38BDF8")
    if phase2_done == 18:
        return ("02 · EXECUTION", "8 / 8 (100% DONE)", "#10B981")
    if phase2_done <= 24:
        return ("03 · PERSISTENCE", f"{phase2_done - 18} / 6 LIVE (ACTIVE)", "#38BDF8")
    return ("PHASE 2 TRACK", f"{phase2_done} / 100 LIVE", "#38BDF8")


def fetch_metrics() -> dict:
    repo = gh_get(f"https://api.github.com/repos/{OWNER}/{FLAGSHIP}")
    commits = gh_get(f"https://api.github.com/repos/{OWNER}/{FLAGSHIP}/commits?per_page=100")
    profile_commits = gh_get(f"https://api.github.com/repos/{OWNER}/{OWNER}/commits?per_page=100")
    readme_obj = gh_get(f"https://api.github.com/repos/{OWNER}/{FLAGSHIP}/readme")
    readme_text = base64.b64decode(readme_obj["content"]).decode("utf-8", errors="ignore")

    m_phase2 = re.search(r"phase\s*2\s*(?:%20|\s)*\((\d+)(?:%2F|/)100\)", readme_text, re.IGNORECASE)
    phase2_done = int(m_phase2.group(1)) if m_phase2 else 14

    m_shots = re.search(r"(\d+)\s*(?:%20|\s)*live\s*(?:%20|\s)*screenshots", readme_text, re.IGNORECASE)
    live_shots = int(m_shots.group(1)) if m_shots else 130

    m_pairs = re.search(r"ATT(?:%26|&)CK-(\d+)(?:%20|\s)*technique", readme_text, re.IGNORECASE)
    attack_pairs = int(m_pairs.group(1)) if m_pairs else 91

    latest_commit = commits[0] if commits else {}
    latest_msg = (latest_commit.get("commit", {}).get("message", "") or "Update").splitlines()[0]
    if len(latest_msg) > 54:
        latest_msg = latest_msg[:51] + "..."
    latest_date = latest_commit.get("commit", {}).get("committer", {}).get("date", "")
    latest_short_date = latest_date.replace("T", " ").replace("Z", " UTC")[:19] if latest_date else "Live"

    today = datetime.datetime.now(datetime.timezone.utc).date()

    # 14-day series for flagship Command Center
    day_counts_14 = {today - datetime.timedelta(days=i): 0 for i in range(13, -1, -1)}
    for c in commits:
        d_str = c.get("commit", {}).get("committer", {}).get("date", "")
        if len(d_str) >= 10:
            d = datetime.date.fromisoformat(d_str[:10])
            if d in day_counts_14:
                day_counts_14[d] += 1
    series = [day_counts_14[today - datetime.timedelta(days=i)] for i in range(13, -1, -1)]

    # 20-week (140-day) contribution matrix (prefers GraphQL when token available, else REST fallback)
    grid_days = 140  # 20 columns x 7 rows
    cal_map: dict[datetime.date, int] = {today - datetime.timedelta(days=i): 0 for i in range(grid_days - 1, -1, -1)}
    total_contributions = 0

    gql_res = gh_graphql(
        """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays { date contributionCount }
                }
              }
            }
          }
        }
        """,
        {"login": OWNER},
    )
    if gql_res and gql_res.get("data", {}).get("user"):
        cal = gql_res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        total_contributions = cal.get("totalContributions", 0)
        for w in cal.get("weeks", []):
            for day in w.get("contributionDays", []):
                d = datetime.date.fromisoformat(day["date"])
                if d in cal_map:
                    cal_map[d] = day["contributionCount"]
    else:
        # REST fallback: aggregate flagship + profile commits
        for c in list(commits) + list(profile_commits):
            d_str = c.get("commit", {}).get("committer", {}).get("date", "")
            if len(d_str) >= 10:
                d = datetime.date.fromisoformat(d_str[:10])
                if d in cal_map:
                    cal_map[d] += 1
        total_contributions = max(sum(cal_map.values()), len(commits) + len(profile_commits))

    active_days_140 = sum(1 for v in cal_map.values() if v > 0)
    peak_day_commits = max(cal_map.values()) if cal_map else 0
    recent_30d = sum(cal_map.get(today - datetime.timedelta(days=i), 0) for i in range(30))
    cal_series = [cal_map[today - datetime.timedelta(days=i)] for i in range(grid_days - 1, -1, -1)]

    track_title, track_status, track_color = compute_active_track(phase2_done)

    return {
        "stars": repo.get("stargazers_count", 0),
        "forks": repo.get("forks_count", 0),
        "size_mb": round(repo.get("size", 0) / 1024, 1),
        "phase2_done": phase2_done,
        "live_shots": live_shots,
        "attack_pairs": attack_pairs,
        "track_title": track_title,
        "track_status": track_status,
        "track_color": track_color,
        "latest_msg": latest_msg,
        "latest_date": latest_short_date,
        "series": series,
        "recent_14d": sum(series),
        "total_contributions": total_contributions,
        "recent_30d": recent_30d,
        "active_days_140": active_days_140,
        "peak_day_commits": peak_day_commits,
        "cal_series": cal_series,
        "synced_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }


def build_telemetry_svg(m: dict) -> str:
    bar_w = 540
    fill_w = max(18, int(bar_w * (m["phase2_done"] / 100.0)))

    chart_x0, chart_y_base, chart_h = 640, 212, 84
    col_step = 38
    max_val = max(max(m["series"]), 1)

    bars_svg, poly_pts, dots_svg = [], [], []
    for idx, val in enumerate(m["series"]):
        cx = chart_x0 + idx * col_step + 12
        bh = max(4, int((val / max_val) * chart_h)) if val > 0 else 4
        by = chart_y_base - bh
        color = "#2DD4BF" if val > 0 else "#1E293B"
        bars_svg.append(
            f'<rect x="{cx - 8}" y="{by}" width="16" height="{bh}" rx="3" fill="{color}" fill-opacity="{0.30 if val > 0 else 0.55}"/>'
        )
        poly_pts.append(f"{cx},{by}")
        if val > 0:
            dots_svg.append(f'<circle cx="{cx}" cy="{by}" r="3.4" fill="#5EEAD4" stroke="#06101D" stroke-width="1.2"/>')

    area_pts = f"{chart_x0 + 12},{chart_y_base} " + " ".join(poly_pts) + f" {chart_x0 + 13 * col_step + 12},{chart_y_base}"
    line_pts = " ".join(poly_pts)

    safe_msg = html.escape(m["latest_msg"])
    safe_date = html.escape(m["latest_date"])
    safe_sync = html.escape(m["synced_utc"])
    safe_track_title = html.escape(m["track_title"])
    safe_track_status = html.escape(m["track_status"])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 284" width="1200" height="284" role="img" aria-labelledby="title desc">
  <title id="title">Live Ashford-Grove-SOC Command Center — Auto-Synced via GitHub Actions</title>
  <desc id="desc">Real-time GitHub telemetry for TOOSHY2/Ashford-Grove-SOC: {m["phase2_done"]}/100 hand-executed scenarios, {m["live_shots"]} live screenshots, {m["attack_pairs"]} ATT&amp;CK pairs, and 14-day commit activity.</desc>
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050B16"/>
      <stop offset="100%" stop-color="#0B1628"/>
    </linearGradient>
    <linearGradient id="progGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0F766E"/>
      <stop offset="55%" stop-color="#2DD4BF"/>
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

  <rect x="0" y="0" width="588" height="284" rx="14" fill="url(#bg)" stroke="#1E3A5F" stroke-width="1.3"/>
  <circle class="live-blink" cx="26" cy="30" r="4.5" fill="#10B981"/>
  <text x="40" y="34" font-family="'Cascadia Code', Consolas, monospace" font-size="11.5" font-weight="700" fill="#5EEAD4" letter-spacing="1.5">LIVE REPOSITORY TELEMETRY · FLAGSHIP</text>
  <rect x="444" y="17" width="124" height="24" rx="5" fill="#0B2A2C" stroke="#14B8A6" stroke-opacity="0.55"/>
  <text x="506" y="33" text-anchor="middle" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5" font-weight="700" fill="#2DD4BF">AUTO-SYNC: 6H</text>

  <text x="24" y="72" font-family="'Segoe UI', -apple-system, Roboto, sans-serif" font-size="22" font-weight="800" fill="#F8FAFC">TOOSHY2 / Ashford-Grove-SOC</text>
  <text x="24" y="94" font-family="'Segoe UI', -apple-system, Roboto, sans-serif" font-size="12.5" fill="#94A3B8">100 ATT&amp;CK Scenarios · 10-VM Segmented Lab · Custom Wazuh Tier-3 SIEM</text>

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

  <text x="24" y="190" font-family="'Cascadia Code', Consolas, monospace" font-size="11.5" font-weight="700" fill="#CBD5E1">PHASE 2 PURPLE TEAM PROGRESS (LIVE)</text>
  <text x="564" y="190" text-anchor="end" font-family="'Cascadia Code', Consolas, monospace" font-size="12" font-weight="700" fill="#2DD4BF">{m["phase2_done"]} / 100 ({m["phase2_done"]}%)</text>
  <rect x="24" y="199" width="{bar_w}" height="11" rx="5.5" fill="#152238"/>
  <rect x="24" y="199" width="{fill_w}" height="11" rx="5.5" fill="url(#progGrad)"/>

  <rect x="24" y="226" width="540" height="42" rx="8" fill="#081220" stroke="#16324F"/>
  <text x="36" y="243" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5" fill="#38BDF8">LATEST COMMIT · {safe_date}</text>
  <text x="36" y="259" font-family="'Cascadia Code', Consolas, monospace" font-size="11" fill="#E2E8F0">{safe_msg}</text>

  <rect x="612" y="0" width="588" height="284" rx="14" fill="url(#bg)" stroke="#1E3A5F" stroke-width="1.3"/>
  <text x="636" y="34" font-family="'Cascadia Code', Consolas, monospace" font-size="11.5" font-weight="700" fill="#38BDF8" letter-spacing="1.5">LIVE 14-DAY COMMIT TELEMETRY (API)</text>
  <text x="1176" y="34" text-anchor="end" font-family="'Cascadia Code', Consolas, monospace" font-size="11" fill="#2DD4BF">{m["recent_14d"]} commits / 14d</text>
  <line x1="636" y1="46" x2="1176" y2="46" stroke="#1E293B" stroke-width="1"/>

  <line x1="640" y1="128" x2="1168" y2="128" stroke="#16243A" stroke-width="1" stroke-dasharray="3 4"/>
  <line x1="640" y1="170" x2="1168" y2="170" stroke="#16243A" stroke-width="1" stroke-dasharray="3 4"/>
  <line x1="640" y1="212" x2="1168" y2="212" stroke="#1E3A5F" stroke-width="1.2"/>

  <polygon points="{area_pts}" fill="url(#areaGrad)"/>
  {"".join(bars_svg)}
  <polyline points="{line_pts}" fill="none" stroke="#2DD4BF" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>
  {"".join(dots_svg)}

  <g transform="translate(636, 62)" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5">
    <rect x="0" y="0" width="172" height="36" rx="7" fill="#0A2825" stroke="#10B981" stroke-opacity="0.65"/>
    <text x="12" y="15" fill="#6EE7B7" font-weight="700">01 · PHISHING</text>
    <text x="12" y="29" fill="#CBD5E1">10 / 10 (100% DONE)</text>

    <rect x="184" y="0" width="172" height="36" rx="7" fill="#0B1F38" stroke="{m["track_color"]}" stroke-opacity="0.65"/>
    <text x="196" y="15" fill="#7DD3FC" font-weight="700">{safe_track_title}</text>
    <text x="196" y="29" fill="#CBD5E1">{safe_track_status}</text>

    <rect x="368" y="0" width="172" height="36" rx="7" fill="#1C192E" stroke="#818CF8" stroke-opacity="0.55"/>
    <text x="380" y="15" fill="#C7D2FE" font-weight="700">PHASE 1 BASELINE</text>
    <text x="380" y="29" fill="#CBD5E1">100 / 100 VERIFIED</text>
  </g>

  <text x="640" y="238" font-family="'Cascadia Code', Consolas, monospace" font-size="10" fill="#64748B">T-13d</text>
  <text x="904" y="238" text-anchor="middle" font-family="'Cascadia Code', Consolas, monospace" font-size="10" fill="#64748B">T-7d</text>
  <text x="1166" y="238" text-anchor="end" font-family="'Cascadia Code', Consolas, monospace" font-size="10" fill="#5EEAD4">TODAY</text>

  <text x="636" y="266" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5" fill="#64748B">SOURCE: api.github.com/repos/TOOSHY2/Ashford-Grove-SOC</text>
  <text x="1176" y="266" text-anchor="end" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5" fill="#5EEAD4">LAST SYNCED: {safe_sync}</text>
</svg>
'''


def build_pulse_svg(m: dict) -> str:
    """Render an executive, dark-teal Contribution Pulse & 20-Week Activity Heatmap SVG."""
    cells_svg = []
    # 20 weeks x 7 days -> clean compact matrix on the right side (x=660..1160, y=58..160)
    cell_size = 12
    gap = 4
    start_x = 842
    start_y = 62
    for idx, cnt in enumerate(m["cal_series"]):
        col = idx // 7
        row = idx % 7
        x = start_x + col * (cell_size + gap)
        y = start_y + row * (cell_size + gap)
        if cnt == 0:
            fill, op = "#122138", "0.85"
        elif cnt <= 2:
            fill, op = "#0F766E", "0.95"
        elif cnt <= 5:
            fill, op = "#14B8A6", "1"
        elif cnt <= 10:
            fill, op = "#2DD4BF", "1"
        else:
            fill, op = "#38BDF8", "1"
        cells_svg.append(f'<rect x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" rx="3" fill="{fill}" fill-opacity="{op}"/>')

    safe_sync = html.escape(m["synced_utc"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 205" width="1200" height="205" role="img" aria-labelledby="title desc">
  <title id="title">TOOSHY2 Engineering Pulse &amp; Live Contribution Matrix</title>
  <desc id="desc">Live GitHub contribution metrics and 20-week activity heatmap for Ali Hayder Fawzi (TOOSHY2): {m["total_contributions"]} contributions, {m["recent_30d"]} in last 30 days, {m["active_days_140"]} active days.</desc>
  <defs>
    <linearGradient id="pBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050B16"/>
      <stop offset="100%" stop-color="#0B1628"/>
    </linearGradient>
    <linearGradient id="pAccent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0F766E"/>
      <stop offset="50%" stop-color="#2DD4BF"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>
    <style>
      @keyframes glowDot {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      .p-blink {{ animation: glowDot 2s ease-in-out infinite; }}
    </style>
  </defs>

  <!-- Unified Executive Card -->
  <rect x="0" y="0" width="1200" height="205" rx="14" fill="url(#pBg)" stroke="#1E3A5F" stroke-width="1.3"/>
  <rect x="0" y="0" width="1200" height="3.5" rx="2" fill="url(#pAccent)"/>

  <!-- Header -->
  <circle class="p-blink" cx="28" cy="30" r="4.5" fill="#2DD4BF"/>
  <text x="42" y="34" font-family="'Cascadia Code', Consolas, monospace" font-size="11.5" font-weight="700" fill="#5EEAD4" letter-spacing="1.6">GITHUB ENGINEERING PULSE · CONTINUOUS DELIVERY</text>
  <text x="1172" y="34" text-anchor="end" font-family="'Cascadia Code', Consolas, monospace" font-size="10.5" fill="#64748B">LIVE MATRIX (20 WEEKS) · SYNCED {safe_sync}</text>
  <line x1="24" y1="46" x2="1176" y2="46" stroke="#1E293B" stroke-width="1"/>

  <!-- Left 4 Crisp Metric Cards -->
  <g transform="translate(24, 62)" font-family="'Segoe UI', -apple-system, Roboto, sans-serif">
    <rect x="0" y="0" width="184" height="114" rx="10" fill="#0B182B" stroke="#18304D"/>
    <rect x="0" y="0" width="4" height="114" rx="2" fill="#2DD4BF"/>
    <text x="20" y="30" font-family="'Cascadia Code', monospace" font-size="10.5" fill="#94A3B8" letter-spacing="1">TOTAL CONTRIBUTIONS</text>
    <text x="20" y="72" font-size="34" font-weight="800" fill="#2DD4BF">{m["total_contributions"]}</text>
    <text x="20" y="96" font-size="11" fill="#64748B">Nov 2025 – Present</text>

    <rect x="198" y="0" width="184" height="114" rx="10" fill="#0B182B" stroke="#18304D"/>
    <rect x="198" y="0" width="4" height="114" rx="2" fill="#38BDF8"/>
    <text x="218" y="30" font-family="'Cascadia Code', monospace" font-size="10.5" fill="#94A3B8" letter-spacing="1">LAST 30 DAYS</text>
    <text x="218" y="72" font-size="34" font-weight="800" fill="#38BDF8">{m["recent_30d"]}</text>
    <text x="218" y="96" font-size="11" fill="#64748B">Active Lab Pushes</text>

    <rect x="396" y="0" width="184" height="114" rx="10" fill="#0B182B" stroke="#18304D"/>
    <rect x="396" y="0" width="4" height="114" rx="2" fill="#10B981"/>
    <text x="416" y="30" font-family="'Cascadia Code', monospace" font-size="10.5" fill="#94A3B8" letter-spacing="1">PEAK DAY VELOCITY</text>
    <text x="416" y="72" font-size="34" font-weight="800" fill="#34D399">{m["peak_day_commits"]}</text>
    <text x="416" y="96" font-size="11" fill="#64748B">Commits / Single Day</text>

    <rect x="594" y="0" width="184" height="114" rx="10" fill="#0B182B" stroke="#18304D"/>
    <rect x="594" y="0" width="4" height="114" rx="2" fill="#F59E0B"/>
    <text x="614" y="30" font-family="'Cascadia Code', monospace" font-size="10.5" fill="#94A3B8" letter-spacing="1">PHASE-2 EVIDENCE</text>
    <text x="614" y="72" font-size="34" font-weight="800" fill="#FBBF24">{m["live_shots"]}</text>
    <text x="614" y="96" font-size="11" fill="#64748B">Verified Live Captures</text>
  </g>

  <!-- Vertical Divider -->
  <line x1="822" y1="62" x2="822" y2="176" stroke="#1E293B" stroke-width="1"/>

  <!-- Right: 20-Week Glowing Cyber-Teal Heatmap -->
  {"".join(cells_svg)}

  <!-- Heatmap Legend -->
  <g transform="translate(842, 180)" font-family="'Cascadia Code', Consolas, monospace" font-size="9.5" fill="#64748B">
    <text x="0" y="9">20-WEEK TELEMETRY HEATMAP</text>
    <text x="206" y="9">Less</text>
    <rect x="236" y="1" width="10" height="10" rx="2" fill="#122138"/>
    <rect x="250" y="1" width="10" height="10" rx="2" fill="#0F766E"/>
    <rect x="264" y="1" width="10" height="10" rx="2" fill="#14B8A6"/>
    <rect x="278" y="1" width="10" height="10" rx="2" fill="#2DD4BF"/>
    <rect x="292" y="1" width="10" height="10" rx="2" fill="#38BDF8"/>
    <text x="308" y="9">More</text>
  </g>
</svg>
'''


def sync_banner(m: dict) -> None:
    if not BANNER_SVG.exists():
        return
    svg = BANNER_SVG.read_text(encoding="utf-8")
    new_line = f"[OK] {m['phase2_done']}/100 P2 · {m['attack_pairs']} ATT&amp;CK · {m['live_shots']} live proofs"
    updated = re.sub(
        r"\[OK\] [0-9/A-Za-z &;·]+live proofs",
        new_line,
        svg,
        count=1,
    )
    if updated != svg:
        BANNER_SVG.write_text(updated, encoding="utf-8")


def main() -> int:
    metrics = fetch_metrics()
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(build_telemetry_svg(metrics), encoding="utf-8")
    PULSE_SVG.write_text(build_pulse_svg(metrics), encoding="utf-8")
    sync_banner(metrics)
    print(f"[+] Updated telemetry, pulse & banner ({metrics['phase2_done']}/100, {metrics['live_shots']} PNGs, {metrics['total_contributions']} contribs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
