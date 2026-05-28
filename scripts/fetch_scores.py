#!/usr/bin/env python3
"""
ESPN FIFA World Cup 2026 score fetcher for the World Cup 2026 site.

Pulls today + a forward window from ESPN's public (unofficial) endpoint and
writes a compact scores.json the site's JS can consume to power the homepage
ticker and scorebug.

Design choices (informed by the Detroit Sports v5 scorebot post-mortem):

- stdlib only (urllib, json, datetime) — runs on stock GitHub Actions runners
  with no pip install step
- single source of truth (ESPN) — no merging with custom data
- single-branch deploy (commits scores.json to main) — the dual-branch v5
  approach is what made the DS scorebot too complex; we keep it flat
- graceful degradation — on any fetch/parse error, we exit 0 and DO NOT
  overwrite an existing scores.json so the site keeps showing the last
  known good data instead of going dark
- name normalization — ESPN uses display names like "USA" or "South Korea"
  while our HTML uses "United States" and "Korea Republic"; the TEAM_ALIASES
  map below handles every mismatch we expect for the 48-team field

Endpoint:
  https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world/scoreboard
  ?dates=YYYYMMDD-YYYYMMDD  (optional window; defaults to the current day)

Run locally:
  python3 scripts/fetch_scores.py
  python3 scripts/fetch_scores.py --window 30   # look 30 days ahead
  python3 scripts/fetch_scores.py --dry-run     # print to stdout, no write
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world/scoreboard"
USER_AGENT = "WorldCup2026-Site-Scorebot/1.0 (+github.com/qzxyrdvhzt-arch/World-Cup-2026)"

# ---------------------------------------------------------------------------
# Team name canonicalization. Keys are how ESPN refers to a team in `displayName`
# or `name`; values are the canonical strings we use in tournamentData/FLAG_MAP.
#
# ESPN is mostly consistent with FIFA's English short names, but a handful of
# teams use a different form. Anything not in this map is passed through
# unchanged. Add an alias whenever a real fixture flags one.
# ---------------------------------------------------------------------------
TEAM_ALIASES = {
    "USA": "United States",
    "United States of America": "United States",
    "U.S.A.": "United States",
    "South Korea": "Korea Republic",
    "Korea, South": "Korea Republic",
    "South Africa RSA": "South Africa",
    "Côte d'Ivoire": "Ivory Coast",
    "Cote d'Ivoire": "Ivory Coast",
    "Türkiye": "Turkey",
    "Turkiye": "Turkey",
    "Czech Republic": "Czechia",
    "Curacao": "Curaçao",
    "DR Congo (Congo DR)": "DR Congo",
    "Congo DR": "DR Congo",
    "Democratic Republic of the Congo": "DR Congo",
    "Bosnia-Herzegovina": "Bosnia and Herzegovina",
    "Bosnia & Herzegovina": "Bosnia and Herzegovina",
    "Cabo Verde": "Cape Verde",
    "Republic of Ireland": "Ireland",  # not in the field, defensive
}

# Mirror of the HTML FLAG_MAP — only used so we can attach a flag emoji to the
# normalized name in the output JSON. Site-side JS can also look up flags from
# the existing in-page FLAG_MAP; we duplicate here so the JSON is self-describing.
FLAG_MAP = {
    "Mexico": "🇲🇽", "South Africa": "🇿🇦", "Korea Republic": "🇰🇷", "Czechia": "🇨🇿",
    "Canada": "🇨🇦", "Bosnia and Herzegovina": "🇧🇦", "Qatar": "🇶🇦", "Switzerland": "🇨🇭",
    "Brazil": "🇧🇷", "Morocco": "🇲🇦", "Haiti": "🇭🇹", "Scotland": "🏴\U000e0067\U000e0062\U000e0073\U000e0063\U000e0074\U000e007f",
    "United States": "🇺🇸", "Paraguay": "🇵🇾", "Australia": "🇦🇺", "Turkey": "🇹🇷",
    "Germany": "🇩🇪", "Curaçao": "🇨🇼", "Ivory Coast": "🇨🇮", "Ecuador": "🇪🇨",
    "Netherlands": "🇳🇱", "Japan": "🇯🇵", "Sweden": "🇸🇪", "Tunisia": "🇹🇳",
    "Belgium": "🇧🇪", "Egypt": "🇪🇬", "Iran": "🇮🇷", "New Zealand": "🇳🇿",
    "Spain": "🇪🇸", "Cape Verde": "🇨🇻", "Saudi Arabia": "🇸🇦", "Uruguay": "🇺🇾",
    "France": "🇫🇷", "Senegal": "🇸🇳", "Iraq": "🇮🇶", "Norway": "🇳🇴",
    "Argentina": "🇦🇷", "Algeria": "🇩🇿", "Austria": "🇦🇹", "Jordan": "🇯🇴",
    "Portugal": "🇵🇹", "DR Congo": "🇨🇩", "Uzbekistan": "🇺🇿", "Colombia": "🇨🇴",
    "England": "🏴\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f",
    "Croatia": "🇭🇷", "Ghana": "🇬🇭", "Panama": "🇵🇦",
}


def canonical_team_name(name: str) -> str:
    if not name:
        return ""
    name = name.strip()
    return TEAM_ALIASES.get(name, name)


def flag_for(name: str) -> str:
    return FLAG_MAP.get(name, "🏳")


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------
def http_get_json(url: str, timeout: int = 15) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read()
    return json.loads(body.decode("utf-8"))


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------
def parse_event(event: dict) -> dict | None:
    """Turn one ESPN event into our compact match dict, or None if unparseable."""
    try:
        comps = event.get("competitions", [])
        if not comps:
            return None
        comp = comps[0]
        competitors = comp.get("competitors", [])
        if len(competitors) < 2:
            return None

        # ESPN tags one competitor as homeAway: "home" and the other "away".
        home_raw = next((c for c in competitors if c.get("homeAway") == "home"), competitors[0])
        away_raw = next((c for c in competitors if c.get("homeAway") == "away"), competitors[1])

        def team_block(c: dict) -> dict:
            team = c.get("team", {})
            name = canonical_team_name(team.get("displayName") or team.get("name") or team.get("shortDisplayName") or "")
            score_raw = c.get("score")
            try:
                score = int(score_raw) if score_raw not in (None, "") else None
            except (TypeError, ValueError):
                score = None
            return {
                "name": name,
                "abbreviation": team.get("abbreviation"),
                "flag": flag_for(name),
                "score": score,
                "winner": bool(c.get("winner")),
            }

        status = comp.get("status", {}) or event.get("status", {})
        stype = status.get("type", {}) or {}
        state = stype.get("state", "")  # "pre" | "in" | "post"
        if state == "in":
            status_str = "LIVE"
        elif state == "post":
            status_str = "FT"
        else:
            status_str = "SCHEDULED"

        # ESPN-provided minute display (e.g. "67'") when live; we mirror it.
        minute = None
        if state == "in":
            disp = status.get("displayClock") or stype.get("shortDetail")
            if disp:
                minute = disp.strip()

        # Date — ESPN returns ISO 8601 UTC, e.g. "2026-06-11T20:00Z"
        date_iso = event.get("date") or comp.get("date") or ""
        try:
            dt_obj = dt.datetime.fromisoformat(date_iso.replace("Z", "+00:00"))
            date_only = dt_obj.date().isoformat()
        except Exception:
            dt_obj = None
            date_only = ""

        venue = (comp.get("venue") or {}).get("fullName") or ""
        city = ((comp.get("venue") or {}).get("address") or {}).get("city") or ""

        # Notes sometimes carry the group letter (e.g. "Group A")
        group_letter = ""
        for note in comp.get("notes", []) or []:
            head = (note.get("headline") or "").strip()
            if head.lower().startswith("group "):
                group_letter = head.split()[-1].upper()
                break

        return {
            "id": str(event.get("id") or comp.get("id") or ""),
            "date": date_only,
            "kickoff_utc": date_iso,
            "status": status_str,
            "status_detail": stype.get("shortDetail") or stype.get("detail") or "",
            "minute": minute,
            "group": group_letter,
            "home": team_block(home_raw),
            "away": team_block(away_raw),
            "venue": venue,
            "city": city,
        }
    except Exception as exc:
        print(f"[fetch_scores] parse_event failed: {exc}", file=sys.stderr)
        return None


def fetch_window(start: dt.date, end: dt.date) -> list[dict]:
    """Fetch every match between two dates (inclusive) from ESPN, normalized."""
    url = f"{ESPN_BASE}?dates={start.strftime('%Y%m%d')}-{end.strftime('%Y%m%d')}&limit=400"
    print(f"[fetch_scores] GET {url}", file=sys.stderr)
    payload = http_get_json(url)
    events = payload.get("events", []) or []
    print(f"[fetch_scores] events returned: {len(events)}", file=sys.stderr)
    out = []
    for e in events:
        parsed = parse_event(e)
        if parsed:
            out.append(parsed)
    return out


def derive_tournament_status(now_utc: dt.datetime) -> str:
    """pre / live / post — based on calendar, not match list."""
    # Tournament window per current FIFA schedule: June 11 – July 19, 2026.
    start = dt.datetime(2026, 6, 11, 0, 0, tzinfo=dt.timezone.utc)
    end = dt.datetime(2026, 7, 20, 0, 0, tzinfo=dt.timezone.utc)
    if now_utc < start:
        return "pre"
    if now_utc < end:
        return "live"
    return "post"


def pick_featured(matches: list[dict], now_utc: dt.datetime) -> dict | None:
    """Pick the single match to highlight in the homepage scorebug.

    Order of preference: LIVE > most recent FT (last 24h) > next SCHEDULED.
    """
    if not matches:
        return None
    live = [m for m in matches if m["status"] == "LIVE"]
    if live:
        return live[0]
    # Most recent final in the last day
    cutoff = now_utc - dt.timedelta(hours=24)
    recent_ft = []
    for m in matches:
        if m["status"] != "FT":
            continue
        try:
            kick = dt.datetime.fromisoformat(m["kickoff_utc"].replace("Z", "+00:00"))
        except Exception:
            continue
        if kick >= cutoff:
            recent_ft.append((kick, m))
    if recent_ft:
        recent_ft.sort(key=lambda x: x[0], reverse=True)
        return recent_ft[0][1]
    # Next scheduled
    upcoming = []
    for m in matches:
        if m["status"] != "SCHEDULED":
            continue
        try:
            kick = dt.datetime.fromisoformat(m["kickoff_utc"].replace("Z", "+00:00"))
        except Exception:
            continue
        if kick >= now_utc:
            upcoming.append((kick, m))
    if upcoming:
        upcoming.sort(key=lambda x: x[0])
        return upcoming[0][1]
    return None


def pick_ticker(matches: list[dict], now_utc: dt.datetime, limit: int = 9) -> list[dict]:
    """Choose the matches the ticker should display, in display order.

    Strategy: any LIVE first, then most recent finals (newest first, up to 3),
    then upcoming scheduled (soonest first), capped at `limit` total.
    """
    live = [m for m in matches if m["status"] == "LIVE"]
    finals = sorted(
        (m for m in matches if m["status"] == "FT"),
        key=lambda m: m.get("kickoff_utc", ""),
        reverse=True,
    )[:3]
    scheduled = sorted(
        (m for m in matches if m["status"] == "SCHEDULED"),
        key=lambda m: m.get("kickoff_utc", ""),
    )
    out: list[dict] = []
    seen = set()
    for m in live + finals + scheduled:
        if m["id"] in seen:
            continue
        out.append(m)
        seen.add(m["id"])
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description="Fetch FIFA WC 2026 scores from ESPN.")
    ap.add_argument("--window", type=int, default=30,
                    help="Days forward to look from today (default 30). Tournament-mode use 1-2.")
    ap.add_argument("--backfill", type=int, default=2,
                    help="Days backward to include (default 2) so recently-finished matches surface.")
    ap.add_argument("--output", type=str, default="data/scores.json",
                    help="Output JSON path (default data/scores.json).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Print to stdout, do not write file.")
    args = ap.parse_args()

    now_utc = dt.datetime.now(tz=dt.timezone.utc)
    today = now_utc.date()
    start = today - dt.timedelta(days=args.backfill)
    end = today + dt.timedelta(days=args.window)

    try:
        matches = fetch_window(start, end)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
        # Soft-fail: log + exit 0 + DO NOT touch the output file. The site keeps
        # serving the previous scores.json (if any).
        print(f"[fetch_scores] ESPN fetch failed: {exc}. Leaving previous output untouched.", file=sys.stderr)
        return 0
    except Exception as exc:
        print(f"[fetch_scores] Unexpected error: {exc}. Leaving previous output untouched.", file=sys.stderr)
        return 0

    if not matches:
        # ESPN returned 0 matches in our window. Pre-tournament this is normal
        # (no scoreboard data yet). Still write a sentinel so the site can render
        # the "tournament hasn't started" state.
        print("[fetch_scores] 0 matches in window. Writing sentinel.", file=sys.stderr)

    out = {
        "generated_at": now_utc.isoformat(),
        "endpoint": ESPN_BASE,
        "window": {"start": start.isoformat(), "end": end.isoformat()},
        "tournament_status": derive_tournament_status(now_utc),
        "match_count": len(matches),
        "matches": matches,
        "ticker": pick_ticker(matches, now_utc),
        "featured": pick_featured(matches, now_utc),
    }

    blob = json.dumps(out, indent=2, ensure_ascii=False, sort_keys=False)

    if args.dry_run:
        print(blob)
        return 0

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(blob + "\n", encoding="utf-8")
    print(f"[fetch_scores] Wrote {output_path} ({len(blob)} bytes, {len(matches)} matches).", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
