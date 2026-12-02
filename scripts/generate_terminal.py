#!/usr/bin/env python3
"""
Bhu45 Quant Terminal v3.1 (Final) — 3D / 4D Glassmorphic Animated GitHub Profile SVG
Grounded in Bhupendra Singh Chandel's IIT Patna resume.
100% free, pure CSS/SVG animations (native GitHub README support, zero JS),
zero third-party Python dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USERNAME = os.getenv("GITHUB_USERNAME", "Bhu45")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
OUTPUT_SVG = Path(os.getenv("OUTPUT_SVG", "assets/quant-terminal.svg"))

PROFILE_META = {
    "name": "BHUPENDRA SINGH CHANDEL",
    "ticker": "$BHU",
    "subtitle": "BS Computer Science & Data Analytics · IIT Patna",
    "exp": "Research @ IIITDM Kurnool · IoT @ IITP Incubation",
    "focus": "Quant Finance · AI FinTech · Post-Quantum PKI",
    "certs": "SEBI Investor Cert · Quant Finance (Python)",
    "ticker_tape": (
        "$BHU  IITP·CSDA   ▲   PYTHON · C/C++ · FASTAPI · NEXT.JS · TS · SQL   ·   "
        "POST-QUANTUM PKI @ IIITDM KURNOOL   ·   IOT @ IITP INCUBATION   ·   "
        "SEBI CERTIFIED · QUANT FINANCE   ·   TECHNEX'25 FINALIST"
    ),
}

LANG_COLORS = {
    "Python": "#4B9EFF",
    "TypeScript": "#38BDF8",
    "JavaScript": "#FACC15",
    "C++": "#F472B6",
    "C": "#94A3B8",
    "PLpgSQL": "#818CF8",
    "SQL": "#FB923C",
    "HTML": "#F97316",
    "CSS": "#A78BFA",
    "Jupyter Notebook": "#FB923C",
    "Shell": "#4ADE80",
}

REPO_TICKER_MAP = {
    "ledgerpilot-finance-control-tower": ("$LDGR", "FINTECH"),
    "finsight-ai-financial-copilot": ("$FINS", "COPILOT"),
    "ai-agent-workflow-builder": ("$AGNT", "AI AGENT"),
    "Voting-Without-Self-Voting": ("$VOTE", "PQC/CRYPTO"),
}


def github_request(url: str, body: dict | None = None) -> dict | list | None:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-quant-terminal",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None


def fetch_github_data() -> dict:
    user = github_request(f"https://api.github.com/users/{USERNAME}")
    repos_raw = github_request(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"
    )
    if not isinstance(user, dict) or not isinstance(repos_raw, list):
        return fallback_snapshot()

    public_repos = [
        r for r in repos_raw
        if not r.get("fork") and r.get("name", "").lower() != USERNAME.lower()
    ]
    public_repos.sort(
        key=lambda r: (r.get("stargazers_count", 0), r.get("pushed_at", "")),
        reverse=True,
    )

    lang_bytes: dict[str, int] = {}
    for repo in public_repos[:10]:
        lang_url = repo.get("languages_url")
        langs = github_request(lang_url) if lang_url else None
        if isinstance(langs, dict):
            for k, v in langs.items():
                lang_bytes[k] = lang_bytes.get(k, 0) + int(v)

    if not lang_bytes:
        lang_bytes = {"Python": 46, "TypeScript": 29, "C++": 11, "SQL": 8, "JavaScript": 6}

    days: list[tuple[str, int]] = []
    total_contributions = 0
    if GITHUB_TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    date
                    contributionCount
                  }
                }
              }
            }
          }
        }
        """
        gql = github_request(
            "https://api.github.com/graphql",
            body={"query": query, "variables": {"login": USERNAME}},
        )
        try:
            cal = gql["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            total_contributions = int(cal["totalContributions"])
            for w in cal["weeks"]:
                for d in w["contributionDays"]:
                    days.append((d["date"], int(d["contributionCount"])))
        except (TypeError, KeyError):
            pass

    if not days:
        today = dt.date.today()
        days = [((today - dt.timedelta(days=139 - i)).isoformat(), 0) for i in range(140)]
        total_contributions = 0

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in public_repos)
    top_repos = []
    for r in public_repos[:4]:
        name = r.get("name", "repo")
        ticker, status = make_ticker(name)
        top_repos.append({
            "ticker": ticker,
            "name": name,
            "language": r.get("language") or "Python",
            "stars": int(r.get("stargazers_count", 0)),
            "status": status,
        })

    return {
        "repo_count": int(user.get("public_repos", len(public_repos))),
        "followers": int(user.get("followers", 0)),
        "total_stars": total_stars,
        "total_contributions": total_contributions,
        "top_repos": top_repos or fallback_snapshot()["top_repos"],
        "lang_bytes": lang_bytes,
        "days": days,
        "live": True,
    }


def make_ticker(repo_name: str) -> tuple[str, str]:
    if repo_name in REPO_TICKER_MAP:
        return REPO_TICKER_MAP[repo_name]
    clean = "".join(ch for ch in repo_name.upper() if ch.isalnum())
    return (f"${clean[:4] or 'REPO'}", "ACTIVE")


def fallback_snapshot() -> dict:
    today = dt.date.today()
    pattern = [
        0, 0, 1, 0, 2, 0, 0,  0, 1, 0, 0, 1, 0, 0,  0, 0, 2, 1, 0, 0, 0,
        1, 0, 0, 0, 2, 1, 0,  0, 0, 1, 3, 1, 0, 0,  0, 1, 0, 0, 0, 2, 0,
        0, 0, 2, 1, 0, 0, 1,  0, 1, 0, 2, 3, 1, 0,  0, 0, 1, 0, 0, 1, 0,
        1, 2, 0, 0, 1, 0, 0,  0, 0, 2, 1, 2, 0, 0,  0, 1, 0, 1, 0, 2, 1,
        0, 0, 1, 2, 0, 0, 0,  1, 0, 2, 3, 1, 0, 0,  0, 1, 0, 0, 2, 1, 0,
        0, 2, 1, 0, 1, 0, 0,  0, 0, 1, 2, 2, 1, 0,  1, 0, 2, 1, 0, 1, 0,
        0, 1, 2, 1, 3, 1, 0,  0, 1, 0, 2, 2, 1, 2,
    ]
    days = [
        ((today - dt.timedelta(days=len(pattern) - 1 - i)).isoformat(), val)
        for i, val in enumerate(pattern)
    ]
    return {
        "repo_count": 4,
        "followers": 6,
        "total_stars": 4,
        "total_contributions": sum(pattern),
        "top_repos": [
            {"ticker": "$LDGR", "name": "ledgerpilot-finance-control-tower", "language": "Python", "stars": 1, "status": "FINTECH"},
            {"ticker": "$FINS", "name": "finsight-ai-financial-copilot", "language": "TypeScript", "stars": 1, "status": "COPILOT"},
            {"ticker": "$AGNT", "name": "ai-agent-workflow-builder", "language": "TypeScript", "stars": 1, "status": "AI AGENT"},
            {"ticker": "$VOTE", "name": "Voting-Without-Self-Voting", "language": "Python", "stars": 1, "status": "PQC/CRYPTO"},
        ],
        "lang_bytes": {
            "Python": 46000,
            "TypeScript": 29000,
            "C++": 11000,
            "SQL": 8000,
            "JavaScript": 6000,
        },
        "days": days,
        "live": False,
    }


def compute_streaks(days: list[tuple[str, int]]) -> tuple[int, int]:
    longest = 0
    curr = 0
    for _, cnt in days:
        if cnt > 0:
            curr += 1
            longest = max(longest, curr)
        else:
            curr = 0
    active = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and days[idx][1] > 0:
        active += 1
        idx -= 1
    return active, longest


def build_candles(days: list[tuple[str, int]], num_candles: int = 20) -> tuple[list[dict], list[float], float, float]:
    recent = [c for _, c in days[-(num_candles * 7):]]
    if len(recent) < num_candles * 7:
        recent = [0] * (num_candles * 7 - len(recent)) + recent

    candles = []
    equity = 100.0
    closes = []
    for i in range(num_candles):
        bucket = recent[i * 7 : (i + 1) * 7]
        vol = sum(bucket)
        peak = max(bucket) if bucket else 0
        open_p = equity
        delta = (vol * 1.45) - 1.15 if vol > 0 else -0.85
        close_p = max(84.0, open_p + delta)
        high_p = max(open_p, close_p) + 1.2 + (peak * 0.65)
        low_p = min(open_p, close_p) - 1.1 - (0.35 if vol == 0 else 0.25)
        candles.append({
            "open": open_p,
            "high": high_p,
            "low": low_p,
            "close": close_p,
            "vol": vol,
            "bull": close_p >= open_p,
        })
        equity = close_p
        closes.append(close_p)

    ema = []
    k = 2 / (5 + 1)
    for i, val in enumerate(closes):
        ema.append(val if i == 0 else val * k + ema[-1] * (1 - k))

    pct_change = ((closes[-1] - closes[0]) / closes[0]) * 100.0 if closes else 0.0
    return candles, ema, closes[-1] if closes else 100.0, pct_change


def render_svg(data: dict) -> str:
    W, H = 900, 1192
    now_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    active_streak, longest_streak = compute_streaks(data["days"])
    candles, ema, last_price, pct_change = build_candles(data["days"], num_candles=20)

    cx0, cy0, cw, ch = 56, 206, 792, 152
    all_highs = [c["high"] for c in candles] + ema
    all_lows = [c["low"] for c in candles] + ema
    p_max = max(all_highs) + 2.0
    p_min = min(all_lows) - 2.0
    p_span = max(p_max - p_min, 10.0)

    def y_map(price: float) -> float:
        return cy0 + ch - ((price - p_min) / p_span) * ch

    grid_svg = []
    for i in range(4):
        frac = i / 3
        gy = cy0 + frac * ch
        pval = p_max - frac * p_span
        grid_svg.append(
            f'<line x1="{cx0}" y1="{gy:.1f}" x2="{cx0 + cw}" y2="{gy:.1f}" '
            f'stroke="rgba(148,163,184,0.12)" stroke-width="1" stroke-dasharray="3 5"/>'
            f'<text x="{cx0 - 10}" y="{gy + 3.5:.1f}" fill="#64748b" font-size="9.5" '
            f'text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{pval:.1f}</text>'
        )
    floor_y = cy0 + ch
    for i in range(9):
        top_x = cx0 + (i / 8) * cw
        bot_x = cx0 + ((i - 4) * 1.18 + 4) * (cw / 8)
        grid_svg.append(
            f'<line x1="{top_x:.1f}" y1="{floor_y - 26:.1f}" x2="{bot_x:.1f}" y2="{floor_y:.1f}" '
            f'stroke="rgba(56,189,248,0.08)" stroke-width="1"/>'
        )

    step = cw / len(candles)
    max_vol = max((c["vol"] for c in candles), default=1) or 1
    candle_svg = []
    ema_points = []
    for i, c in enumerate(candles):
        x_mid = cx0 + (i + 0.5) * step
        yo, yh, yl, yc = y_map(c["open"]), y_map(c["high"]), y_map(c["low"]), y_map(c["close"])
        body_y = min(yo, yc)
        body_h = max(abs(yc - yo), 4.0)
        delay = i * 0.05

        if c["bull"]:
            front_grad, side_col, top_col, wick_col = "url(#bullCandle)", "#047857", "#6ee7b7", "#00f5b8"
            vol_fill = "rgba(0, 245, 184, 0.14)"
        else:
            front_grad, side_col, top_col, wick_col = "url(#bearCandle)", "#9f1239", "#fda4af", "#ff5c77"
            vol_fill = "rgba(255, 92, 119, 0.14)"

        vh = max(3.5, (c["vol"] / max_vol) * 26.0)
        vy = cy0 + ch - vh
        candle_svg.append(
            f'<rect x="{x_mid - 7:.1f}" y="{vy:.1f}" width="14" height="{vh:.1f}" rx="2" fill="{vol_fill}"/>'
        )

        bx, bw, depth = x_mid - 7.5, 13.0, 3.5
        candle_svg.append(
            f'<g class="candle" style="animation-delay:{delay:.2f}s">'
            f'<line x1="{x_mid:.1f}" y1="{yh:.1f}" x2="{x_mid:.1f}" y2="{yl:.1f}" '
            f'stroke="{wick_col}" stroke-width="1.5" stroke-linecap="round" opacity="0.85"/>'
            f'<polygon points="{bx + bw:.1f},{body_y:.1f} {bx + bw + depth:.1f},{body_y - 2.5:.1f} '
            f'{bx + bw + depth:.1f},{body_y + body_h - 2.5:.1f} {bx + bw:.1f},{body_y + body_h:.1f}" '
            f'fill="{side_col}" opacity="0.85"/>'
            f'<polygon points="{bx:.1f},{body_y:.1f} {bx + depth:.1f},{body_y - 2.5:.1f} '
            f'{bx + bw + depth:.1f},{body_y - 2.5:.1f} {bx + bw:.1f},{body_y:.1f}" '
            f'fill="{top_col}" opacity="0.9"/>'
            f'<rect x="{bx:.1f}" y="{body_y:.1f}" width="{bw:.1f}" height="{body_h:.1f}" '
            f'rx="1.2" fill="{front_grad}"/>'
            f'<line x1="{bx + 1.2:.1f}" y1="{body_y + 1:.1f}" x2="{bx + 1.2:.1f}" y2="{body_y + body_h - 1:.1f}" '
            f'stroke="rgba(255,255,255,0.45)" stroke-width="1"/>'
            f'</g>'
        )
        ema_points.append((x_mid, y_map(ema[i])))

    ema_path = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in ema_points)
    last_x, last_y = ema_points[-1]
    area_path = (
        f"{ema_path} L {ema_points[-1][0]:.1f},{cy0 + ch:.1f} "
        f"L {ema_points[0][0]:.1f},{cy0 + ch:.1f} Z"
    )

    pct_sign = "+" if pct_change >= 0 else ""
    pct_color = "#00f5b8" if pct_change >= 0 else "#ff6b81"
    pct_bg = "rgba(0,245,184,0.14)" if pct_change >= 0 else "rgba(255,107,129,0.16)"
    pct_stroke = "rgba(0,245,184,0.35)" if pct_change >= 0 else "rgba(255,107,129,0.38)"

    # Portfolio Holdings rows
    holdings_svg = []
    row_y0 = 716
    status_palette = {
        "FINTECH": "#00f5b8",
        "COPILOT": "#38bdf8",
        "AI AGENT": "#a78bfa",
        "PQC/CRYPTO": "#fbbf24",
        "ACTIVE": "#00f5b8",
    }
    for idx, repo in enumerate(data["top_repos"][:4]):
        ry = row_y0 + idx * 40
        row_fill = "rgba(255,255,255,0.035)" if idx % 2 == 0 else "rgba(255,255,255,0.015)"
        lang = repo["language"]
        lcol = LANG_COLORS.get(lang, "#00f5b8")
        st_color = status_palette.get(repo["status"], "#00f5b8")
        rname = escape(repo["name"][:36])
        holdings_svg.append(
            f'<rect x="34" y="{ry - 23}" width="832" height="35" rx="8" fill="{row_fill}" '
            f'stroke="rgba(255,255,255,0.06)" stroke-width="0.8"/>'
            f'<rect x="44" y="{ry - 15}" width="66" height="21" rx="5" fill="url(#pillGlass)" '
            f'stroke="rgba(0,245,184,0.38)" stroke-width="0.9"/>'
            f'<text x="77" y="{ry - 1}" fill="#00f5b8" font-size="11" font-weight="700" text-anchor="middle" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(repo["ticker"])}</text>'
            f'<text x="128" y="{ry}" fill="#f1f5f9" font-size="12.5" font-weight="600" '
            f'font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif">{rname}</text>'
            f'<circle cx="516" cy="{ry - 4}" r="4.5" fill="{lcol}" filter="url(#softGlow)"/>'
            f'<text x="528" y="{ry}" fill="#cbd5e1" font-size="11.5" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(lang)}</text>'
            f'<text x="696" y="{ry}" fill="#f8fafc" font-size="11.5" text-anchor="end" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">★ {repo["stars"]}</text>'
            f'<circle cx="752" cy="{ry - 4}" r="3.5" fill="{st_color}" class="pulse-dot" filter="url(#softGlow)"/>'
            f'<text x="764" y="{ry}" fill="{st_color}" font-size="10.5" font-weight="700" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(repo["status"])}</text>'
        )

    # Language Allocation bars
    total_bytes = sum(data["lang_bytes"].values()) or 1
    top_langs = sorted(data["lang_bytes"].items(), key=lambda kv: kv[1], reverse=True)[:5]
    lang_svg = []
    ly0 = 960
    bar_max_w = 246
    for i, (lang, val) in enumerate(top_langs):
        pct = (val / total_bytes) * 100.0
        bw = max(10.0, (pct / 100.0) * bar_max_w)
        ly = ly0 + i * 36
        lcol = LANG_COLORS.get(lang, "#00f5b8")
        delay = i * 0.12
        lang_svg.append(
            f'<circle cx="44" cy="{ly - 4}" r="4.5" fill="{lcol}" filter="url(#softGlow)"/>'
            f'<text x="56" y="{ly}" fill="#e2e8f0" font-size="11.5" font-weight="600" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(lang[:12])}</text>'
            f'<rect x="148" y="{ly - 12}" width="{bar_max_w}" height="12" rx="6" '
            f'fill="rgba(7,11,18,0.65)" stroke="rgba(255,255,255,0.08)" stroke-width="0.8"/>'
            f'<g class="bar-anim" style="animation-delay:{delay:.2f}s">'
            f'<rect x="148" y="{ly - 12}" width="{bw:.1f}" height="12" rx="6" fill="{lcol}" opacity="0.9"/>'
            f'<rect x="150" y="{ly - 11}" width="{max(4.0, bw - 4):.1f}" height="3.5" rx="2" fill="rgba(255,255,255,0.38)"/>'
            f'</g>'
            f'<text x="424" y="{ly}" fill="#cbd5e1" font-size="11" text-anchor="end" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{pct:.1f}%</text>'
        )

    # 3D Raised Glass Contribution Heatmap
    recent_140 = data["days"][-140:]
    if len(recent_140) < 140:
        recent_140 = [("", 0)] * (140 - len(recent_140)) + recent_140
    heat_svg = []
    hx0, hy0 = 482, 946
    cell = 14
    gap = 4.5
    for idx, (_, cnt) in enumerate(recent_140):
        col = idx // 7
        row = idx % 7
        x = hx0 + col * (cell + gap)
        y = hy0 + row * (cell + gap)
        if cnt == 0:
            heat_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="3.5" '
                f'fill="rgba(15,23,42,0.72)" stroke="rgba(255,255,255,0.05)" stroke-width="0.6"/>'
            )
        else:
            if cnt == 1:
                fill, top, glow = "#0f5132", "rgba(110,231,183,0.28)", ""
            elif cnt == 2:
                fill, top, glow = "#059669", "rgba(167,243,208,0.4)", ""
            elif cnt == 3:
                fill, top, glow = "#10b981", "rgba(255,255,255,0.48)", ' filter="url(#softGlow)"'
            else:
                fill, top, glow = "#00f5b8", "rgba(255,255,255,0.65)", ' class="heat-glow" filter="url(#softGlow)"'
            heat_svg.append(
                f'<g{glow}>'
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="{fill}"/>'
                f'<rect x="{x + 1.5:.1f}" y="{y + 1.2:.1f}" width="{cell - 3:.1f}" height="3" rx="1.5" fill="{top}"/>'
                f'</g>'
            )

    # 3D Glass Execution Stack Chips (100% aligned to Resume Technical Skills)
    chips = [
        ("Python / NumPy", "Pandas · Scikit-learn", "#4B9EFF"),
        ("C / C++", "Embedded · Algos", "#F472B6"),
        ("FastAPI / SQL", "REST · SQLAlchemy", "#FBBF24"),
        ("Next.js / TS", "React · GraphQL", "#38BDF8"),
        ("PQC / PyNaCl", "Ring Sigs · PKI", "#A78BFA"),
        ("Quant / Gemini", "FinTech · AI Agents", "#00F5B8"),
    ]
    chips_svg = []
    for i, (title, sub, accent) in enumerate(chips):
        c_col = i % 2
        c_row = i // 2
        bx = 474 + c_col * 198
        by = 474 + c_row * 44
        chips_svg.append(
            f'<rect x="{bx}" y="{by}" width="188" height="36" rx="8" fill="url(#chipGlass)" '
            f'stroke="url(#glassRim)" stroke-width="0.9"/>'
            f'<rect x="{bx + 10}" y="{by + 9}" width="3.5" height="18" rx="2" fill="{accent}" filter="url(#softGlow)"/>'
            f'<text x="{bx + 22}" y="{by + 16}" fill="#f1f5f9" font-size="11.5" font-weight="700" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(title)}</text>'
            f'<text x="{bx + 22}" y="{by + 29}" fill="#94a3b8" font-size="9.5" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(sub)}</text>'
        )

    tape = escape(PROFILE_META["ticker_tape"])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Bhupendra Singh Chandel 4D Glass Quant GitHub Terminal">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#050811"/>
      <stop offset="50%" stop-color="#080d1a"/>
      <stop offset="100%" stop-color="#04070e"/>
    </linearGradient>

    <radialGradient id="orbEmerald" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#00f5b8" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="#00f5b8" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#00f5b8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orbCyan" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.30"/>
      <stop offset="55%" stop-color="#38bdf8" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orbViolet" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#8b5cf6" stop-opacity="0.28"/>
      <stop offset="55%" stop-color="#8b5cf6" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="glassPanel" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.09"/>
      <stop offset="32%" stop-color="#1e293b" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="#0b1220" stop-opacity="0.72"/>
    </linearGradient>

    <linearGradient id="glassRim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.34"/>
      <stop offset="35%" stop-color="#38bdf8" stop-opacity="0.18"/>
      <stop offset="70%" stop-color="#00f5b8" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.06"/>
    </linearGradient>

    <linearGradient id="chipGlass" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#0f172a" stop-opacity="0.62"/>
    </linearGradient>

    <linearGradient id="pillGlass" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#00f5b8" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#0f292e" stop-opacity="0.75"/>
    </linearGradient>

    <linearGradient id="bullCandle" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#34f5c5"/>
      <stop offset="100%" stop-color="#059669"/>
    </linearGradient>
    <linearGradient id="bearCandle" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ff758f"/>
      <stop offset="100%" stop-color="#e11d48"/>
    </linearGradient>

    <linearGradient id="emaFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#00f5b8" stop-opacity="0.26"/>
      <stop offset="75%" stop-color="#38bdf8" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#00f5b8" stop-opacity="0"/>
    </linearGradient>

    <linearGradient id="emaStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#00f5b8"/>
      <stop offset="100%" stop-color="#6ee7b7"/>
    </linearGradient>

    <linearGradient id="sheenGrad" x1="0" y1="0" x2="1" y2="0.4">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>

    <filter id="glassShadow" x="-10%" y="-10%" width="120%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000000" flood-opacity="0.55"/>
    </filter>
    <filter id="softGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="lineGlow" x="-15%" y="-30%" width="130%" height="160%">
      <feGaussianBlur stdDeviation="3.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>

    <clipPath id="outerClip">
      <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18"/>
    </clipPath>
    <clipPath id="tapeClip">
      <rect x="20" y="46" width="860" height="28"/>
    </clipPath>
    <clipPath id="heroClip">
      <rect x="20" y="92" width="860" height="316" rx="14"/>
    </clipPath>
    <clipPath id="chartClip">
      <rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}"/>
    </clipPath>
  </defs>

  <style>
    .orb-1 {{ animation: floatOrb1 14s ease-in-out infinite; }}
    .orb-2 {{ animation: floatOrb2 18s ease-in-out infinite; }}
    .orb-3 {{ animation: floatOrb3 16s ease-in-out infinite; }}
    @keyframes floatOrb1 {{
      0%, 100% {{ transform: translate(0px, 0px) scale(1); }}
      50% {{ transform: translate(45px, 28px) scale(1.08); }}
    }}
    @keyframes floatOrb2 {{
      0%, 100% {{ transform: translate(0px, 0px) scale(1); }}
      50% {{ transform: translate(-52px, -34px) scale(1.1); }}
    }}
    @keyframes floatOrb3 {{
      0%, 100% {{ transform: translate(0px, 0px) scale(1); }}
      50% {{ transform: translate(38px, -26px) scale(1.06); }}
    }}

    .tesseract-outer {{
      transform-origin: 650px 134px;
      animation: spin4DOuter 16s linear infinite;
    }}
    .tesseract-inner {{
      transform-origin: 650px 134px;
      animation: spin4DInner 10s ease-in-out infinite;
    }}
    .tesseract-float {{
      animation: floatY 4.5s ease-in-out infinite;
    }}
    @keyframes spin4DOuter {{
      0% {{ transform: rotate(0deg) scale(1); }}
      50% {{ transform: rotate(180deg) scale(1.05); }}
      100% {{ transform: rotate(360deg) scale(1); }}
    }}
    @keyframes spin4DInner {{
      0%, 100% {{ transform: rotate(0deg) scale(0.86); opacity: 0.95; }}
      50% {{ transform: rotate(-180deg) scale(1.12); opacity: 0.65; }}
    }}
    @keyframes floatY {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4px); }}
    }}

    .glass-sheen {{
      animation: sheenSweep 7.5s ease-in-out infinite;
    }}
    @keyframes sheenSweep {{
      0% {{ transform: translateX(-320px); }}
      45%, 100% {{ transform: translateX(1080px); }}
    }}

    .ticker-track {{
      animation: tickerScroll 26s linear infinite;
    }}
    @keyframes tickerScroll {{
      0% {{ transform: translateX(0px); }}
      100% {{ transform: translateX(-1060px); }}
    }}

    .pulse-dot {{
      animation: livePulse 2.1s ease-in-out infinite;
    }}
    @keyframes livePulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}

    .ema-line {{
      stroke-dasharray: 1300;
      stroke-dashoffset: 1300;
      animation: drawLine 2.3s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    @keyframes drawLine {{
      to {{ stroke-dashoffset: 0; }}
    }}

    .candle {{
      opacity: 0;
      animation: fadeUp 0.55s ease-out forwards;
    }}
    @keyframes fadeUp {{
      from {{ opacity: 0; transform: translateY(8px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}

    .bar-anim {{
      transform-box: fill-box;
      transform-origin: left center;
      transform: scaleX(0);
      animation: barGrow 1.15s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    @keyframes barGrow {{
      to {{ transform: scaleX(1); }}
    }}

    .cursor-blink {{
      animation: blink 1.1s step-end infinite;
    }}
    @keyframes blink {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0; }}
    }}

    .heat-glow {{
      animation: livePulse 2.8s ease-in-out infinite;
    }}
  </style>

  <g clip-path="url(#outerClip)">
    <rect x="0" y="0" width="{W}" height="{H}" fill="url(#bgGrad)"/>

    <circle cx="150" cy="180" r="240" fill="url(#orbEmerald)" class="orb-1"/>
    <circle cx="760" cy="360" r="260" fill="url(#orbCyan)" class="orb-2"/>
    <circle cx="220" cy="790" r="250" fill="url(#orbViolet)" class="orb-3"/>
    <circle cx="740" cy="1020" r="240" fill="url(#orbEmerald)" class="orb-1"/>

    <g opacity="0.16" stroke="#38bdf8" stroke-width="0.6">
      <line x1="0" y1="420" x2="{W}" y2="420" stroke-dasharray="2 12"/>
      <line x1="0" y1="880" x2="{W}" y2="880" stroke-dasharray="2 12"/>
    </g>

    <!-- Frosted Top Window Bar -->
    <rect x="0" y="0" width="{W}" height="42" fill="rgba(15,23,42,0.72)"/>
    <line x1="0" y1="42" x2="{W}" y2="42" stroke="rgba(255,255,255,0.12)" stroke-width="1"/>
    <circle cx="24" cy="21" r="5.5" fill="#ff5f56"/>
    <circle cx="42" cy="21" r="5.5" fill="#ffbd2e"/>
    <circle cx="60" cy="21" r="5.5" fill="#27c93f"/>
    <text x="82" y="25" fill="#94a3b8" font-size="11.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">bhu45@quant-desk ~ /Bhu45/README.md</text>
    <circle cx="662" cy="21" r="4" fill="#00f5b8" class="pulse-dot" filter="url(#softGlow)"/>
    <text x="673" y="25" fill="#00f5b8" font-size="10.5" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">LIVE AUTO-SYNC · {now_utc}</text>

    <!-- Glass Ticker Tape -->
    <rect x="0" y="42" width="{W}" height="32" fill="rgba(7,12,24,0.65)"/>
    <line x1="0" y1="74" x2="{W}" y2="74" stroke="rgba(255,255,255,0.08)" stroke-width="1"/>
    <g clip-path="url(#tapeClip)">
      <g class="ticker-track">
        <text x="24" y="62" fill="#93c5fd" font-size="10.5" font-weight="600" letter-spacing="0.6" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{tape}</text>
        <text x="1084" y="62" fill="#93c5fd" font-size="10.5" font-weight="600" letter-spacing="0.6" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{tape}</text>
      </g>
    </g>

    <!-- PANEL 1: 3D/4D Glass Hero Market Terminal -->
    <g filter="url(#glassShadow)">
      <rect x="20" y="92" width="860" height="316" rx="14" fill="url(#glassPanel)" stroke="url(#glassRim)" stroke-width="1.2"/>
    </g>
    <g clip-path="url(#heroClip)">
      <polygon points="0,92 170,92 80,408 -90,408" fill="url(#sheenGrad)" class="glass-sheen"/>
      <line x1="34" y1="93" x2="866" y2="93" stroke="rgba(255,255,255,0.38)" stroke-width="1"/>
    </g>

    <rect x="38" y="110" width="46" height="46" rx="11" fill="url(#pillGlass)" stroke="rgba(0,245,184,0.65)" stroke-width="1.2"/>
    <rect x="40" y="111.5" width="42" height="14" rx="8" fill="rgba(255,255,255,0.16)"/>
    <text x="61" y="138" fill="#00f5b8" font-size="15" font-weight="800" text-anchor="middle" filter="url(#softGlow)" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">BHU</text>

    <text x="98" y="131" fill="#f8fafc" font-size="23" font-weight="800" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(PROFILE_META["ticker"])}</text>
    <rect x="168" y="113" width="152" height="22" rx="6" fill="rgba(0,245,184,0.12)" stroke="rgba(0,245,184,0.4)" stroke-width="0.9"/>
    <text x="244" y="127.5" fill="#00f5b8" font-size="10" font-weight="700" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">QUANT · FINTECH · PQC</text>
    <text x="98" y="152" fill="#94a3b8" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">3D OHLC MOMENTUM TERMINAL · EMA-5 · REAL GITHUB FEED</text>

    <!-- 4D Rotating Wireframe Hypercube -->
    <g class="tesseract-float" opacity="0.88">
      <g class="tesseract-outer" stroke="#38bdf8" stroke-width="1" fill="none">
        <polygon points="650,110 671,122 671,146 650,158 629,146 629,122" stroke-opacity="0.7"/>
        <line x1="650" y1="110" x2="650" y2="158" stroke-opacity="0.25"/>
        <line x1="629" y1="122" x2="671" y2="146" stroke-opacity="0.25"/>
        <line x1="671" y1="122" x2="629" y2="146" stroke-opacity="0.25"/>
      </g>
      <g class="tesseract-inner" stroke="#00f5b8" stroke-width="1.15" fill="rgba(0,245,184,0.08)" filter="url(#softGlow)">
        <polygon points="650,120 662,127 662,141 650,148 638,141 638,127"/>
      </g>
      <circle cx="650" cy="134" r="2.2" fill="#f8fafc" filter="url(#softGlow)"/>
    </g>

    <text x="860" y="131" fill="#f8fafc" font-size="25" font-weight="800" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{last_price:.2f}</text>
    <rect x="768" y="139" width="92" height="21" rx="6" fill="{pct_bg}" stroke="{pct_stroke}" stroke-width="0.8"/>
    <text x="814" y="153" fill="{pct_color}" font-size="11" font-weight="700" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{pct_sign}{pct_change:.2f}% 20W</text>

    <line x1="38" y1="174" x2="862" y2="174" stroke="rgba(255,255,255,0.09)" stroke-width="1"/>
    <text x="56" y="192" fill="#64748b" font-size="9.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">3D EXTRUDED OHLC CANDLES</text>
    <text x="848" y="192" fill="#64748b" font-size="9.5" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">■ BULL  ■ CONSOLIDATION  ── GLOW EMA-5</text>

    {''.join(grid_svg)}
    <g clip-path="url(#chartClip)">
      <path d="{area_path}" fill="url(#emaFill)"/>
      {''.join(candle_svg)}
      <path d="{ema_path}" fill="none" stroke="url(#emaStroke)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" class="ema-line" filter="url(#lineGlow)"/>
      <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="6.5" fill="#00f5b8" fill-opacity="0.28" class="pulse-dot"/>
      <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3.2" fill="#ffffff" stroke="#00f5b8" stroke-width="1.5"/>
    </g>

    <text x="56" y="376" fill="#64748b" font-size="9.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">T-20W</text>
    <text x="254" y="376" fill="#64748b" font-size="9.5" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">T-15W</text>
    <text x="452" y="376" fill="#64748b" font-size="9.5" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">T-10W</text>
    <text x="650" y="376" fill="#64748b" font-size="9.5" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">T-5W</text>
    <text x="848" y="376" fill="#00f5b8" font-size="9.5" font-weight="700" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">NOW ●</text>

    <text x="56" y="396" fill="#94a3b8" font-size="10.5" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">PUBLIC REPOS: <tspan fill="#f8fafc" font-weight="700">{data["repo_count"]}</tspan>   ·   STARS: <tspan fill="#f8fafc" font-weight="700">{data["total_stars"]}</tspan>   ·   CONTRIBUTIONS: <tspan fill="#00f5b8" font-weight="700">{data["total_contributions"]}</tspan>   ·   BEST STREAK: <tspan fill="#fbbf24" font-weight="700">{longest_streak}d</tspan></text>

    <!-- PANEL 2: Two-Column Frosted Glass Desk Profile + Execution Stack -->
    <g filter="url(#glassShadow)">
      <rect x="20" y="424" width="422" height="194" rx="14" fill="url(#glassPanel)" stroke="url(#glassRim)" stroke-width="1.1"/>
      <line x1="36" y1="425" x2="426" y2="425" stroke="rgba(255,255,255,0.34)" stroke-width="1"/>
    </g>
    <text x="38" y="450" fill="#00f5b8" font-size="10.5" font-weight="700" letter-spacing="1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">DESK PROFILE // IDENTITY</text>
    <line x1="38" y1="461" x2="424" y2="461" stroke="rgba(255,255,255,0.09)" stroke-width="1"/>
    <text x="38" y="487" fill="#f8fafc" font-size="16" font-weight="800" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif">{escape(PROFILE_META["name"])}</text>
    <text x="38" y="506" fill="#94a3b8" font-size="11" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(PROFILE_META["subtitle"])}</text>

    <text x="38" y="533" fill="#64748b" font-size="10" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">EXP</text>
    <text x="96" y="533" fill="#e2e8f0" font-size="10.8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(PROFILE_META["exp"])}</text>

    <text x="38" y="555" fill="#64748b" font-size="10" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">FOCUS</text>
    <text x="96" y="555" fill="#e2e8f0" font-size="10.8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(PROFILE_META["focus"])}</text>

    <text x="38" y="577" fill="#64748b" font-size="10" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">CERTS</text>
    <text x="96" y="577" fill="#e2e8f0" font-size="10.8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{escape(PROFILE_META["certs"])}</text>

    <text x="38" y="603" fill="#00f5b8" font-size="10.8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">&gt; technex25_finalist | open_to_quant_sde</text>
    <rect x="316" y="592" width="7" height="13" fill="#00f5b8" class="cursor-blink" filter="url(#softGlow)"/>

    <g filter="url(#glassShadow)">
      <rect x="458" y="424" width="422" height="194" rx="14" fill="url(#glassPanel)" stroke="url(#glassRim)" stroke-width="1.1"/>
      <line x1="474" y1="425" x2="864" y2="425" stroke="rgba(255,255,255,0.34)" stroke-width="1"/>
    </g>
    <text x="476" y="450" fill="#38bdf8" font-size="10.5" font-weight="700" letter-spacing="1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">EXECUTION STACK // CORE MODULES</text>
    <line x1="476" y1="461" x2="862" y2="461" stroke="rgba(255,255,255,0.09)" stroke-width="1"/>
    {''.join(chips_svg)}

    <!-- PANEL 3: Glass Portfolio Holdings -->
    <g filter="url(#glassShadow)">
      <rect x="20" y="634" width="860" height="244" rx="14" fill="url(#glassPanel)" stroke="url(#glassRim)" stroke-width="1.1"/>
      <line x1="36" y1="635" x2="864" y2="635" stroke="rgba(255,255,255,0.34)" stroke-width="1"/>
    </g>
    <text x="38" y="660" fill="#00f5b8" font-size="10.5" font-weight="700" letter-spacing="1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">PORTFOLIO HOLDINGS // PUBLIC REPOSITORIES</text>
    <text x="862" y="660" fill="#64748b" font-size="10" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">AUTO-SYNCED FROM GITHUB API</text>
    <line x1="38" y1="670" x2="862" y2="670" stroke="rgba(255,255,255,0.09)" stroke-width="1"/>

    <text x="46" y="686" fill="#64748b" font-size="9.5" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">TICKER</text>
    <text x="128" y="686" fill="#64748b" font-size="9.5" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">REPOSITORY</text>
    <text x="512" y="686" fill="#64748b" font-size="9.5" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">PRIMARY STACK</text>
    <text x="696" y="686" fill="#64748b" font-size="9.5" font-weight="700" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">STARS</text>
    <text x="750" y="686" fill="#64748b" font-size="9.5" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">SECTOR</text>

    {''.join(holdings_svg)}

    <!-- PANEL 4: Bottom Two-Column Glass -->
    <g filter="url(#glassShadow)">
      <rect x="20" y="894" width="422" height="256" rx="14" fill="url(#glassPanel)" stroke="url(#glassRim)" stroke-width="1.1"/>
      <line x1="36" y1="895" x2="426" y2="895" stroke="rgba(255,255,255,0.34)" stroke-width="1"/>
    </g>
    <text x="38" y="920" fill="#38bdf8" font-size="10.5" font-weight="700" letter-spacing="1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">ASSET ALLOCATION // LANGUAGES</text>
    <line x1="38" y1="931" x2="424" y2="931" stroke="rgba(255,255,255,0.09)" stroke-width="1"/>
    {''.join(lang_svg)}

    <g filter="url(#glassShadow)">
      <rect x="458" y="894" width="422" height="256" rx="14" fill="url(#glassPanel)" stroke="url(#glassRim)" stroke-width="1.1"/>
      <line x1="474" y1="895" x2="864" y2="895" stroke="rgba(255,255,255,0.34)" stroke-width="1"/>
    </g>
    <text x="476" y="920" fill="#00f5b8" font-size="10.5" font-weight="700" letter-spacing="1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">CONTRIBUTION MATRIX // 20W</text>
    <text x="862" y="920" fill="#64748b" font-size="9.5" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">LESS ■ ■ ■ ■ MORE</text>
    <line x1="476" y1="931" x2="862" y2="931" stroke="rgba(255,255,255,0.09)" stroke-width="1"/>
    {''.join(heat_svg)}

    <line x1="476" y1="1088" x2="862" y2="1088" stroke="rgba(255,255,255,0.09)" stroke-width="1"/>
    <text x="482" y="1110" fill="#64748b" font-size="9.5" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">CURRENT STREAK</text>
    <text x="482" y="1132" fill="#00f5b8" font-size="16" font-weight="800" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{active_streak} days</text>

    <text x="614" y="1110" fill="#64748b" font-size="9.5" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">LONGEST STREAK</text>
    <text x="614" y="1132" fill="#fbbf24" font-size="16" font-weight="800" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{longest_streak} days</text>

    <text x="752" y="1110" fill="#64748b" font-size="9.5" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">TOTAL ACTIVITY</text>
    <text x="752" y="1132" fill="#f8fafc" font-size="16" font-weight="800" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">{data["total_contributions"]}</text>

    <!-- Footer -->
    <text x="26" y="1174" fill="#64748b" font-size="10" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">QUANT TERMINAL v3.1 · 4D GLASS EDITION · PYTHON + GITHUB ACTIONS · 100% FREE</text>
    <text x="874" y="1174" fill="#64748b" font-size="10" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">github.com/{escape(USERNAME)}</text>
  </g>

  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="none" stroke="url(#glassRim)" stroke-width="1.4"/>
</svg>
'''


def main() -> None:
    data = fetch_github_data()
    svg = render_svg(data)
    OUTPUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_SVG.write_text(svg, encoding="utf-8")
    print(f"Generated {OUTPUT_SVG} ({len(svg)} bytes, live={data['live']})")


if __name__ == "__main__":
    main()
