#!/usr/bin/env python3
"""
Prediction-market discovery for the crypto exit monitor.

Finds Polymarket and Kalshi markets about breaking cryptography (elliptic
curves, RSA, lattices, quantum computers, AI-proved maths) and reports three
aggregate signals:

  NEW MARKETS   Markets on these topics created recently. Someone opening a
                market on a niche topic such as "RSA-2048 factored" is a sign
                a rumour is spreading, even if the market never trades. (The
                RSA-2048 market appeared at 03:22 UTC on 30 Nov 2026, 1.5
                hours after Hoskinson posted his title hash.)
  BURSTS        Weeks in which more markets were created on a topic than
                usual.
  ATTENTION     Existing markets whose 24-hour volume is far above their
                own average, or whose price moved 10 points or more in a day.

It also lists the largest open market in each topic (for example "Will
Satoshi move any Bitcoin in 2026?", which pays out if the coins on Satoshi's
exposed-key addresses move: the first thing an elliptic-curve break would
put at risk).

Aggregate only: it reads market listings (titles, dates, prices, volumes)
and never fetches trades, order books or account data. The creator address
Polymarket includes in market listings is not stored.

Free data, no keys: Polymarket Gamma API and Kalshi public API.

Usage (Python 3.8+, standard library only):
    python3 pm_discover.py --events events.csv               # daily update and report
    python3 pm_discover.py --backfill --events events.csv    # first run: also fetch closed Polymarket markets
    python3 pm_discover.py --offline --events events.csv     # re-report from the cache
    python3 pm_discover.py --offline --now 2026-11-30        # new markets and bursts as of a past day

If the --events file doesn't exist, the script stops before downloading and
says so.

Prints a short brief (also written to pm_report.txt): new markets since the previous
download, one line per event; a watchlist of key markets from pm_watchlist.csv with the
change since the previous download; the busiest attention markets with real money in
them; and any burst this week. The full report goes to pm_report_full.txt (--full prints
it). pm_watchlist.csv has columns label,platform,match: a market is found by looking for
the match text in its question, case ignored (platform blank = either).

Writes pm_report.txt, pm_report_full.txt and pm_markets.csv; caches pm_data/markets.json,
pm_data/snapshots.csv (one row per market per day, so attention can later
be judged against each market's own history) and pm_data/last_run.json.

If a platform can't be reached (after 3 network failures in a row its
remaining requests are skipped), the report says so at the top, marks its
markets [old], leaves them out of the attention section, and the script
exits with status 2 after writing the report.

Australia: Polymarket's domains may not resolve. Since August 2025 the ACMA
has directed Australian internet providers to block Polymarket, and they
usually do it at the DNS level, so every Polymarket request fails with
"Name or service not known" ([Errno -2]) and the report shows "polymarket
FAILED". Check with `dig +short gamma-api.polymarket.com` (empty) against
`dig +short gamma-api.polymarket.com @1.1.1.1` (addresses). One fix on a
systemd-resolved system is to send only Polymarket lookups to a public
resolver, in /etc/systemd/resolved.conf.d/polymarket.conf:
    [Resolve]
    DNS=1.1.1.1 1.0.0.1
    Domains=~polymarket.com
then `sudo systemctl restart systemd-resolved`. A one-off "Temporary failure
in name resolution" ([Errno -3]) on a single Kalshi request is different: a
passing glitch, and a re-run usually succeeds.
"""
import argparse
import csv
import json
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

GAMMA = "https://gamma-api.polymarket.com"
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"

# Topic -> pattern matched (case-insensitive) against event title plus market question.
TOPICS = {
    "ecc": r"\becdsa\b|elliptic[- ]curve|secp256k1|ed25519|\bschnorr\b|private keys?\b"
           r"|\bsatoshi\b.{0,40}\b(move|moves|moved|coins?|wallets?|bitcoin|btc)\b"
           r"|\bq-?day\b|\bbip[- ]?360\b|\bp2qrh\b"
           r"|quantum.{0,40}\b(bitcoin|btc|ethereum|eth|crypto|wallets?)\b"
           r"|\b(bitcoin|btc|ethereum)\b.{0,40}\bquantum",
    # bare "RSA" also means South Africa in sports listings, so it needs a number or crypto context
    "rsa": r"\brsa[- ]?\d{3,4}\b|\brsa (encryption|keys?|cryptosystem|challenge|signatures?|algorithm)\b"
           r"|\bfactor(ed|ing|ised|ized|isation|ization)\b|integer factori",
    "lattice_pq": r"lattice|post[- ]quantum|\bpqc\b|\bml-?kem\b|\bml-?dsa\b|\bkyber\b|\bdilithium\b"
                  r"|\bsphincs\b|\blwe\b|quantum[- ](resistant|resistance|safe|proof)|\bqrl\b",
    "quantum_hw": r"quantum comput|\bqubits?\b|\bshor'?s?\b"
                  r"|\bquantum (break|breaks|broke|attack|attacks|advantage|supremacy)\b",
    # "AES" alone is also a company ticker; "Encrypted" is a gaming team name
    "crypto_general": r"\bencrypt(ion|ions)?\b|\bdecrypt|cryptograph|cryptanaly|cryptosystem|\bsha-?256\b|\bsha-?3\b"
                      r"|\baes[- ]?(128|192|256)\b|\baes (encryption|cipher|keys?)\b"
                      r"|hash function|\bcirg\b|code[- ]?break"
                      r"|\b(crack|cracks|cracked|cracking|break|breaks|broke|broken)\b.{0,30}\b(encryption|cryptography|keys?)\b",
    "ai_math": r"\bp ?(vs\.?|versus|=|!=|≠) ?np\b|millennium prize|riemann|navier|yang[- ]mills"
               # "Erdős" alone also matches people (a chess player, Viktor Erdős): require "problem"
               r"|hodge conjecture|swinnerton|erd(o|ő|ö)s(['’]s)? (problems?|conjectures?)",
}
TOPIC_RE = {k: re.compile(v, re.I) for k, v in TOPICS.items()}
# Polymarket's 5-minute crypto price series; "what will X say" mention markets; company earnings
EXCLUDE_RE = re.compile(r"\bup or down\b|\bsay\b.{0,40}\b(during|at|in|on)\b|\bmention|\bearnings\b", re.I)

SEARCH_TERMS = [
    "quantum", "satoshi", "RSA", "ECDSA", "elliptic curve", "private key", "encryption",
    "cryptography", "cryptanalysis", "lattice", "post-quantum", "quantum-resistant",
    "factored", "SHA-256", "Q-Day", "P vs NP", "Millennium Prize", "Riemann",
]
GAMMA_TAGS = ["science", "ai", "tech"]   # newest events in these tags, filtered by TOPICS

NEW_DAYS = 14          # "new" = created within this many days
BURST_MIN = 3          # a burst week needs at least this many new events in a topic...
BURST_MULT = 3.0       # ...and more than this multiple of the topic's median week
BASELINE_WEEKS = 26
SPIKE_MULT = 5.0       # 24h volume at least this multiple of the market's usual day
SPIKE_MIN_VOL = 1000.0
MOVE_POINTS = 0.10     # one-day price move that counts as attention
MOVE_MIN_VOL = 100.0
BRIEF_ATTENTION = 8       # the brief lists at most this many attention markets...
BRIEF_MIN_VOLUME = 5000.0 # ...with at least this much traded in total (tiny markets are noise)
WATCH_THIN = 100.0        # watchlist markets with less than this traded in 24 hours are marked thin


# ---------- helpers ----------

def num(v):
    try:
        x = float(v)
        return x if x == x else None
    except (TypeError, ValueError):
        return None


_TS = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2}))?)?")


def parse_ts(s):
    """ISO date/time (any fraction, Z or offset ignored as UTC) -> aware datetime, or None."""
    if not s:
        return None
    m = _TS.match(str(s))
    if not m:
        return None
    y, mo, d, h, mi, se = (int(x) if x else 0 for x in m.groups())
    try:
        return datetime(y, mo, d, h, mi, se, tzinfo=timezone.utc)
    except ValueError:
        return None


def fmt_ts(dt):
    return dt.strftime("%Y-%m-%d %H:%M") if dt else "?"


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ") if dt else ""


def topics_of(text):
    if not text or EXCLUDE_RE.search(text):
        return []
    return [k for k, r in TOPIC_RE.items() if r.search(text)]


def money(x):
    if x is None:
        return "?"
    if x >= 1e6:
        return f"${x / 1e6:.1f}M"
    if x >= 1e3:
        return f"${x / 1e3:.1f}k"
    return f"${x:.0f}"


def prob(x):
    return "?" if x is None else f"{100 * x:.1f}%"


HEADERS = [
    {"User-Agent": "pm_discover/1.1", "Accept": "application/json"},
    # some endpoints answer 406 to the first set; fall back to plain browser-style headers
    {"User-Agent": "Mozilla/5.0 (compatible; pm_discover/1.1)", "Accept": "*/*"},
]


def get_json(url, tries=3):
    h = 0
    for k in range(tries + 1):
        req = urllib.request.Request(url, headers=HEADERS[h])
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 406 and h + 1 < len(HEADERS):
                h += 1
                continue
            if e.code in (429, 500, 502, 503, 504) and k + 1 < tries:
                time.sleep(2 * (k + 1))
                continue
            raise
        except urllib.error.URLError:
            if k + 1 < tries:
                time.sleep(2 * (k + 1))
                continue
            raise
    return None


class Fetcher:
    """Counts requests for one platform and stops after repeated network failures."""
    GIVE_UP_AFTER = 3   # network failures in a row (DNS, connection, timeout)

    def __init__(self, name, log):
        self.name, self.log = name, log
        self.requests = self.failed = self.streak = 0
        self.abandoned = False

    def get(self, url, what):
        self.requests += 1
        if self.abandoned:
            self.failed += 1
            return None
        try:
            d = get_json(url)
            self.streak = 0
            return d
        except urllib.error.HTTPError as ex:   # the server answered: not a network outage
            self.failed += 1
            self.streak = 0
            self.log(f"  {self.name} {what} failed: {ex}")
        except Exception as ex:                # DNS, connection refused, timeout...
            self.failed += 1
            self.streak += 1
            self.log(f"  {self.name} {what} failed: {ex}")
            if self.streak >= self.GIVE_UP_AFTER:
                self.abandoned = True
                self.log(f"  {self.name}: {self.streak} network failures in a row; skipping its remaining requests")
        return None

    def state(self):
        if self.failed == 0:
            return "ok"
        return "failed" if self.failed >= self.requests else "partial"

    def summary(self):
        return {"state": self.state(), "requests": self.requests, "failed": self.failed}


# ---------- Polymarket ----------

def _jlist(v):
    if isinstance(v, list):
        return v
    try:
        x = json.loads(v or "[]")
        return x if isinstance(x, list) else []
    except (TypeError, ValueError):
        return []


def pm_records(event, now):
    """One record per Polymarket market whose event title + question matches a topic."""
    out = []
    title = event.get("title") or ""
    slug = event.get("slug") or ""
    ev_created = parse_ts(event.get("createdAt"))
    for m in event.get("markets") or []:
        q = m.get("question") or title
        tops = topics_of(title + " | " + q)
        if not tops:
            continue
        outcomes = _jlist(m.get("outcomes"))
        prices = [num(p) for p in _jlist(m.get("outcomePrices"))]
        price = prices[0] if prices else num(m.get("lastTradePrice"))
        created = parse_ts(m.get("createdAt")) or ev_created
        out.append({
            "key": f"polymarket:{m.get('id')}",
            "platform": "polymarket",
            "event_id": str(event.get("id") or ""),
            "event_title": title,
            "market_id": str(m.get("id") or ""),
            "question": q,
            "topics": ";".join(tops),
            "created": iso(min(x for x in (created, ev_created) if x) if (created or ev_created) else None),
            "end": iso(parse_ts(m.get("endDate") or event.get("endDate"))),
            "closed": bool(m.get("closed") or event.get("closed")),
            "outcome": str(outcomes[0]) if outcomes else "Yes",
            "price": price,
            "volume": next((num(m.get(f)) for f in ("volumeNum", "volume", "volumeClob")
                            if num(m.get(f)) is not None), None),
            "volume_24h": num(m.get("volume24hr")),
            "change_1d": num(m.get("oneDayPriceChange")),
            "url": f"https://polymarket.com/event/{slug}" if slug else "",
        })
    return out


def fetch_polymarket(backfill, max_pages, log, f):
    events = {}

    def add(evs):
        for e in evs or []:
            if isinstance(e, dict) and e.get("id") is not None:
                events[str(e["id"])] = e

    modes = [{}]
    if backfill:
        modes.append({"events_status": "closed", "keep_closed_markets": 1})
    for term in SEARCH_TERMS:
        for extra in modes:
            for page in range(1, max_pages + 1):
                params = {"q": term, "limit_per_type": 50, "page": page, **extra}
                d = f.get(f"{GAMMA}/public-search?" + urllib.parse.urlencode(params), f"search '{term}'")
                if d is None:   # keep going: one failed term shouldn't stop the run
                    break
                add((d or {}).get("events"))
                if not ((d or {}).get("pagination") or {}).get("hasMore"):
                    break
                time.sleep(0.2)
    for tag in GAMMA_TAGS:
        for offset in (0, 50, 100, 150):
            params = {"tag_slug": tag, "order": "createdAt", "ascending": "false", "limit": 50, "offset": offset}
            d = f.get(f"{GAMMA}/events?" + urllib.parse.urlencode(params), f"tag '{tag}'")
            if d is None:
                break
            add(d if isinstance(d, list) else [])
            time.sleep(0.2)
    log(f"  Polymarket: {len(events)} events returned")
    return list(events.values())


# ---------- Kalshi ----------

def _kalshi_price(m, field_dollars, field_cents):
    v = num(m.get(field_dollars))
    if v is None:
        c = num(m.get(field_cents))
        v = c / 100 if c is not None else None
    return v


def kalshi_records(event, now):
    out = []
    title = event.get("title") or ""
    sub = event.get("sub_title") or ""
    series = event.get("series_ticker") or ""
    for m in event.get("markets") or []:
        q = m.get("title") or title
        extra = " ".join(x for x in (m.get("yes_sub_title"), m.get("subtitle")) if x)
        tops = topics_of(" | ".join((title, sub, q, extra)))
        if not tops:
            continue
        last = _kalshi_price(m, "last_price_dollars", "last_price")
        prev = _kalshi_price(m, "previous_price_dollars", "previous_price")
        vol = num(m.get("volume_fp")) if m.get("volume_fp") is not None else num(m.get("volume"))
        v24 = num(m.get("volume_24h_fp")) if m.get("volume_24h_fp") is not None else num(m.get("volume_24h"))
        status = (m.get("status") or "").lower()
        out.append({
            "key": f"kalshi:{m.get('ticker')}",
            "platform": "kalshi",
            "event_id": event.get("event_ticker") or "",
            "event_title": title + (f" ({sub})" if sub else ""),
            "market_id": m.get("ticker") or "",
            "question": q + (f" [{extra}]" if extra and extra not in q else ""),
            "topics": ";".join(tops),
            "created": iso(parse_ts(m.get("created_time")) or parse_ts(m.get("open_time"))),
            "end": iso(parse_ts(m.get("close_time"))),
            "closed": status not in ("active", "open", "initialized", "unopened", ""),
            "outcome": "Yes",
            "price": last,
            "volume": vol,
            "volume_24h": v24,
            "change_1d": (last - prev) if (last is not None and prev is not None) else None,
            "url": f"https://kalshi.com/markets/{series.lower()}" if series else "",
        })
    return out


def fetch_kalshi(max_pages, log, f):
    events, cursor = [], ""
    for _ in range(max_pages):
        params = {"status": "open", "limit": 200, "with_nested_markets": "true"}
        if cursor:
            params["cursor"] = cursor
        d = f.get(f"{KALSHI}/events?" + urllib.parse.urlencode(params), "events")
        if d is None:
            break
        events += (d or {}).get("events") or []
        cursor = (d or {}).get("cursor") or ""
        if not cursor:
            break
        time.sleep(0.1)
    log(f"  Kalshi: {len(events)} open events returned")
    return events


# ---------- cache ----------

FIELDS = ["key", "platform", "topics", "created", "end", "closed", "event_id", "event_title",
          "market_id", "question", "outcome", "price", "change_1d", "volume", "volume_24h",
          "first_seen", "last_seen", "url"]


def load_catalogue(d):
    p = os.path.join(d, "markets.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def save_catalogue(d, cat):
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "markets.json")
    with open(p + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(cat, fh, indent=1, sort_keys=True)
    os.replace(p + ".tmp", p)


def merge(cat, records, now):
    stamp = iso(now)
    for r in records:
        old = cat.get(r["key"], {})
        r["first_seen"] = old.get("first_seen") or stamp
        r["last_seen"] = stamp
        # an earlier, more complete creation time wins
        if old.get("created") and (not r["created"] or old["created"] < r["created"]):
            r["created"] = old["created"]
        cat[r["key"]] = {k: r.get(k) for k in FIELDS}
    return cat


def retag(cat):
    """Apply the current topic patterns to cached markets, so pattern fixes reach old entries."""
    out = {}
    for k, r in cat.items():
        tops = topics_of((r.get("event_title") or "") + " | " + (r.get("question") or ""))
        if tops:
            r["topics"] = ";".join(tops)
            out[k] = r
    return out


def save_run(d, now, status):
    prev = load_run(d).get("time")
    with open(os.path.join(d, "last_run.json"), "w", encoding="utf-8") as fh:
        json.dump({"time": iso(now), "prev_time": prev, "status": status}, fh, indent=1)


def load_run(d):
    p = os.path.join(d, "last_run.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def write_snapshots(d, records, day):
    p = os.path.join(d, "snapshots.csv")
    rows = []
    if os.path.exists(p):
        with open(p, newline="", encoding="utf-8") as fh:
            rows = [x for x in csv.DictReader(fh) if x["date"] != day]
    seen = set()
    for r in records:
        if r["key"] in seen:
            continue
        seen.add(r["key"])
        rows.append({"date": day, "key": r["key"],
                     "price": "" if r["price"] is None else r["price"],
                     "volume": "" if r["volume"] is None else r["volume"],
                     "volume_24h": "" if r["volume_24h"] is None else r["volume_24h"]})
    rows.sort(key=lambda x: (x["date"], x["key"]))
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["date", "key", "price", "volume", "volume_24h"])
        w.writeheader()
        w.writerows(rows)


def load_snapshots(d):
    p = os.path.join(d, "snapshots.csv")
    hist = {}
    if os.path.exists(p):
        with open(p, newline="", encoding="utf-8") as fh:
            for x in csv.DictReader(fh):
                hist.setdefault(x["key"], []).append((x["date"], num(x["volume_24h"]), num(x["price"])))
    for v in hist.values():
        v.sort()
    return hist


def load_events(path):
    ev = []
    if path and os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as fh:
            for x in csv.DictReader(fh):
                dt = parse_ts(x.get("date"))
                if dt:
                    ev.append((dt.date(), x.get("label", "")))
    return sorted(ev)


# ---------- analysis ----------

def nearest_event(day, events, within=3):
    best = None
    for d, label in events:
        gap = (day - d).days
        if abs(gap) <= within and (best is None or abs(gap) < abs(best[0])):
            best = (gap, label)
    if not best:
        return ""
    gap, label = best
    when = "same day as" if gap == 0 else (f"{gap}d after" if gap > 0 else f"{-gap}d before")
    return f"{when}: {label}"


def week_start(d):
    return d - timedelta(days=d.weekday())


def weekly_bursts(recs, now, n_weeks=12):
    """New events per topic per week, and the weeks that count as bursts."""
    first = {}
    for r in recs:
        if not r["_created"]:
            continue
        for t in r["topics"].split(";"):
            k = (r["platform"], r["event_id"], t)
            if k not in first or r["_created"] < first[k]:
                first[k] = r["_created"]
    counts = {}
    for (_, _, t), dt in first.items():
        if dt <= now:
            counts[(t, week_start(dt.date()))] = counts.get((t, week_start(dt.date())), 0) + 1
    this_week = week_start(now.date())
    weeks = [this_week - timedelta(weeks=i) for i in range(n_weeks - 1, -1, -1)]
    bursts = []
    for w in weeks:
        for t in TOPICS:
            c = counts.get((t, w), 0)
            base = [counts.get((t, w - timedelta(weeks=i)), 0) for i in range(1, BASELINE_WEEKS + 1)]
            med = statistics.median(base)
            if c >= BURST_MIN and c > BURST_MULT * med:
                bursts.append((w, t, c, med))
    return weeks, counts, bursts


def attention(recs, hist, now):
    """Open, freshly downloaded markets with a volume spike or a big one-day price move."""
    today = now.date()
    att = []
    for r in recs:
        if r.get("closed") or r["_stale"]:
            continue
        reasons = []
        v, v24, ch = r.get("volume"), r.get("volume_24h"), r.get("change_1d")
        if v is not None and v24 is not None and r["_created"]:
            age = max((now - r["_created"]).total_seconds() / 86400, 1.0)
            usual = max(v - v24, 0.0) / max(age - 1, 1.0)
            if v24 >= SPIKE_MIN_VOL and age >= 3 and v24 >= SPIKE_MULT * max(usual, 1.0):
                reasons.append(f"24h volume {money(v24)} vs usual {money(usual)}/day")
        h = [x for x in hist.get(r["key"], []) if x[0] < today.isoformat() and x[1] is not None]
        if v24 is not None and len(h) >= 7:
            med = statistics.median(x[1] for x in h[-30:])
            if v24 >= SPIKE_MIN_VOL and v24 >= SPIKE_MULT * max(med, 1.0):
                reasons.append(f"24h volume {money(v24)} vs median {money(med)} in {len(h[-30:])} snapshots")
        if ch is not None and abs(ch) >= MOVE_POINTS and (v24 or 0) >= MOVE_MIN_VOL:
            reasons.append(f"price moved {100 * ch:+.1f} points in a day")
        if reasons:
            att.append((r, reasons))
    att.sort(key=lambda x: -(x[0].get("volume_24h") or 0))
    return att


def _prepare(recs, run):
    run_time = (run or {}).get("time") or ""
    for r in recs:
        r["_created"] = parse_ts(r.get("created"))
        # not refreshed by the latest download: its prices and volumes are old
        r["_stale"] = bool(run_time) and (r.get("last_seen") or "") < run_time


def _cleanup(recs):
    for r in recs:
        r.pop("_created", None)
        r.pop("_stale", None)


def _status_lines(run):
    status = (run or {}).get("status") or {}
    if not status:
        return []
    parts = [f"{name} {st['state'].upper()}" + ("" if st["state"] == "ok"
             else f" ({st['failed']} of {st['requests']} requests failed)") for name, st in status.items()]
    return [f"Last download {fmt_ts(parse_ts(run.get('time')))} UTC: " + "; ".join(parts) + "."]


def load_watchlist(path):
    """pm_watchlist.csv: label, platform (blank = any), text to find in the market question.
    Lines starting with # are comments."""
    if not path or not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8") as fh:
        rows = [ln for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
    return [x for x in csv.DictReader(rows) if (x.get("match") or "").strip()]


def brief(cat, hist, now, run, watch):
    """A short daily report: what changed since the previous download."""
    recs = list(cat.values())
    _prepare(recs, run)
    since = parse_ts((run or {}).get("prev_time"))
    if not since and (run or {}).get("time"):
        # older last_run.json files don't record the previous download: use the last snapshot day before it
        cur_day = parse_ts(run["time"]).date().isoformat()
        days = sorted({x[0] for h in hist.values() for x in h if x[0] < cur_day})
        since = parse_ts(days[-1]) if days else None
    B = [f"Prediction markets, as of {fmt_ts(now)} UTC"] + _status_lines(run)
    if any(st["state"] != "ok" for st in ((run or {}).get("status") or {}).values()):
        B.append("  Some markets weren't refreshed: their figures are from an earlier download and marked [old].")

    # new markets since the previous download, one line per event
    B.append("")
    if since:
        cut = now - timedelta(days=NEW_DAYS)
        fresh = [r for r in recs if (r.get("first_seen") or "") > iso(since)
                 and r["_created"] and r["_created"] >= cut]
        B.append(f"New markets since the previous download ({fmt_ts(since)} UTC):" + ("" if fresh else " none"))
        groups = {}
        for r in fresh:
            groups.setdefault((r["platform"], r["event_id"] or r["key"]), []).append(r)
        for (plat, _), rs in sorted(groups.items(), key=lambda kv: min(r["_created"] for r in kv[1])):
            prices = [r["price"] for r in rs if r.get("price") is not None]
            pr = (prob(min(prices)) if len(set(prices)) <= 1 else f"{prob(min(prices))}-{prob(max(prices))}") if prices else "-"
            vol = sum(r.get("volume") or 0 for r in rs)
            title = (rs[0].get("event_title") or rs[0]["question"])[:90]
            B.append(f"  {fmt_ts(min(r['_created'] for r in rs))}  {plat:10} [{rs[0]['topics']}] {title}")
            B.append(f"      {len(rs)} contract{'s' if len(rs) > 1 else ''}, Yes {pr}, volume {money(vol)}")
    else:
        B.append("New markets: no earlier download recorded yet.")

    # watchlist
    B.append("")
    if watch is None:
        B.append("Watchlist: none (list markets in pm_watchlist.csv)")
    else:
        B.append(f"Watchlist (Yes price; change since the previous download; 24h volume; "
                 f"thin = under {money(WATCH_THIN)} traded in 24h, so the price says little):")
        prev_day = since.date().isoformat() if since else None
        for w in watch:
            plat, m = (w.get("platform") or "").strip().lower(), w["match"].strip().lower()
            rs = [r for r in recs if m in (r.get("question") or "").lower() and (not plat or r["platform"] == plat)]
            label = (w.get("label") or w["match"]).strip()
            if not rs:
                B.append(f"  {label[:48]:48}  not found")
                continue
            r = max(rs, key=lambda r: r.get("volume") or 0)
            ch = ""
            if prev_day:
                old = [x for x in hist.get(r["key"], []) if x[0] <= prev_day and x[2] is not None]
                if old and r.get("price") is not None:
                    ch = f"{100 * (r['price'] - old[-1][2]):+5.1f}"
            tag = " (closed)" if r.get("closed") else (" [old]" if r["_stale"] else "")
            if not r.get("closed") and r.get("volume_24h") is not None and r["volume_24h"] < WATCH_THIN:
                tag += " thin"
            B.append(f"  {label[:48]:48} {prob(r.get('price')):>6} {ch:>6}  {money(r.get('volume_24h')):>8}{tag}")

    # attention, filtered to markets with real money in them
    att = [(r, why) for r, why in attention(recs, hist, now) if (r.get("volume") or 0) >= BRIEF_MIN_VOLUME]
    B += ["", f"Attention (markets with {money(BRIEF_MIN_VOLUME)}+ traded; top {BRIEF_ATTENTION} by 24h volume):"
              + ("" if att else " none")]
    for r, why in att[:BRIEF_ATTENTION]:
        B.append(f"  {r['platform']:10} {r['question'][:95]}")
        B.append(f"      Yes {prob(r['price'])}; " + "; ".join(why))

    _, _, bursts = weekly_bursts(recs, now)
    this_week = week_start(now.date())
    cur = [b for b in bursts if b[0] == this_week]
    if cur:
        B += ["", "Bursts this week: " + "; ".join(f"{t} {c} new events (median {med:g})" for _, t, c, med in cur)]
    B += ["", "Full report: pm_report_full.txt. A new market or a spike is a reason to look for the rumour",
          "behind it, not evidence of advance knowledge."]
    _cleanup(recs)
    return "\n".join(B) + "\n"


def analyse(cat, hist, events, now, new_days=NEW_DAYS, lookback=False, run=None):
    L = []
    today = now.date()
    recs = list(cat.values())
    run = run or {}
    run_time = run.get("time") or ""
    _prepare(recs, run)
    L.append(f"Prediction-market discovery report, as of {fmt_ts(now)} UTC")
    status = run.get("status") or {}
    if status:
        parts = []
        for name, st in status.items():
            parts.append(f"{name} {st['state'].upper()}" + ("" if st["state"] == "ok"
                         else f" ({st['failed']} of {st['requests']} requests failed)"))
        L.append(f"Last download {fmt_ts(parse_ts(run_time))} UTC: " + "; ".join(parts) + ".")
        bad = [n for n, st in status.items() if st["state"] != "ok"]
        if bad:
            last_ok = {}
            for r in recs:
                if r["platform"] in bad and r["_stale"] and not r.get("closed"):
                    last_ok[r["platform"]] = max(last_ok.get(r["platform"], ""), r.get("last_seen") or "")
            L.append("WARNING: " + ", ".join(bad) + " did not download completely. Its markets that weren't")
            L.append("  returned keep figures from an earlier download"
                     + (" (" + "; ".join(f"{n}: {fmt_ts(parse_ts(t))} UTC" for n, t in sorted(last_ok.items())) + ")"
                        if last_ok else "") + ",")
            L.append("  are marked [old] in section 4 and left out of section 3. New markets may be missing from section 1.")
    L.append(f"Catalogue: {len(recs)} markets on these topics "
             f"({sum(1 for r in recs if r['platform'] == 'polymarket')} Polymarket, "
             f"{sum(1 for r in recs if r['platform'] == 'kalshi')} Kalshi), "
             f"{sum(1 for r in recs if not r.get('closed'))} open.")
    L.append("Topics: " + ", ".join(TOPICS) + ".")

    # 1. New markets
    cutoff = now - timedelta(days=new_days)
    new = [r for r in recs if r["_created"] and cutoff <= r["_created"] <= now]
    new.sort(key=lambda r: r["_created"], reverse=True)
    L += ["", f"1. NEW MARKETS (created in the last {new_days} days): {len(new)}"]
    if not new:
        L.append("   none")
    for r in new:
        ev = nearest_event(r["_created"].date(), events)
        L.append(f"   {fmt_ts(r['_created'])}  {r['platform']:10} [{r['topics']}]")
        L.append(f"      {r['question'][:110]}")
        L.append(f"      {r['outcome']} {prob(r['price'])}, volume {money(r['volume'])}"
                 + ("  (closed)" if r.get("closed") else "") + (f"  | {ev}" if ev else ""))
        if r.get("url"):
            L.append(f"      {r['url']}")

    # 2. Bursts: events (not markets) created per topic per week
    weeks, counts, bursts = weekly_bursts(recs, now)
    flagged = {(w, t) for w, t, _, _ in bursts}
    L += ["", "2. NEW EVENTS PER WEEK, by topic (weeks start Monday; * = burst: "
              f">= {BURST_MIN} and > {BURST_MULT:g}x the topic's median week over the prior {BASELINE_WEEKS} weeks)"]
    L.append("   week of     " + "".join(f"{t[:12]:>13}" for t in TOPICS))
    for w in weeks:
        cells = []
        for t in TOPICS:
            c = counts.get((t, w), 0)
            flag = (w, t) in flagged
            cells.append(f"{(str(c) + ('*' if flag else '')):>13}")
        L.append(f"   {w.isoformat()}  " + "".join(cells))
    if bursts:
        for w, t, c, med in bursts:
            L.append(f"   burst: {t}, week of {w}: {c} new events (median {med:g})")
    L.append("   Closed markets are only partly covered unless the cache was built with --backfill.")

    if lookback:
        L += ["", "3-4. Skipped: --now looks back, but prices and volumes in the cache are current ones."]
        _cleanup(recs)
        return "\n".join(L) + "\n"

    # 3. Attention
    L += ["", "3. ATTENTION (open markets)"]
    att = attention(recs, hist, now)
    if not att:
        L.append("   none")
    for r, reasons in att:
        L.append(f"   {r['platform']:10} [{r['topics']}] {r['question'][:100]}")
        L.append(f"      now {r['outcome']} {prob(r['price'])}; " + "; ".join(reasons))

    # 4. Largest open market per topic
    L += ["", "4. LARGEST OPEN MARKETS BY TOPIC (top 3 by total volume)"]
    for t in TOPICS:
        rs = sorted((r for r in recs if not r.get("closed") and t in r["topics"].split(";")),
                    key=lambda r: -(r.get("volume") or 0))[:3]
        L.append(f"   {t}:" + ("" if rs else " none"))
        for r in rs:
            ch = r.get("change_1d")
            L.append(f"      {r['outcome']} {prob(r['price']):>6}"
                     + (f" ({100 * ch:+.1f} 1d)" if ch is not None else "")
                     + f"  vol {money(r.get('volume'))}, 24h {money(r.get('volume_24h'))}"
                     + f"  {r['platform']}: {r['question'][:80]}"
                     + (f"  [old: {fmt_ts(parse_ts(r.get('last_seen')))}]" if r["_stale"] else ""))
    L += ["", "A new market or a spike is a reason to look for the rumour behind it, not evidence of",
          "advance knowledge. Many markets on these topics are tiny; one trader can move them."]
    _cleanup(recs)
    return "\n".join(L) + "\n"


def write_csv(cat, path):
    rows = sorted(cat.values(), key=lambda r: (r.get("created") or "", r["key"]), reverse=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in FIELDS})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default="pm_data", help="cache folder")
    ap.add_argument("--out-prefix", default="pm", help="prefix for the report and CSV")
    ap.add_argument("--events", help="CSV with date,label of known public events")
    ap.add_argument("--offline", action="store_true", help="skip downloading; report from the cache")
    ap.add_argument("--backfill", action="store_true",
                    help="also search closed Polymarket markets (do this on the first run)")
    ap.add_argument("--new-days", type=int, default=NEW_DAYS, help="window for 'new' markets")
    ap.add_argument("--max-pages", type=int, default=5, help="Polymarket pages per search term")
    ap.add_argument("--kalshi-pages", type=int, default=200, help="max pages of open Kalshi events")
    ap.add_argument("--now", help="report as of this UTC date or time (for looking back)")
    ap.add_argument("--watchlist", default="pm_watchlist.csv",
                    help="CSV of key markets for the brief (label,platform,match); default pm_watchlist.csv")
    ap.add_argument("--full", action="store_true",
                    help="print the full report (it is always written to pm_report_full.txt)")
    a = ap.parse_args()
    if a.events and not os.path.isfile(a.events):
        sys.exit(f"Events file not found: {a.events!r}. Check the name, or leave out --events. Nothing was downloaded.")

    now = parse_ts(a.now) if a.now else datetime.now(timezone.utc).replace(microsecond=0)
    if a.now and len(a.now) <= 10:
        now = now + timedelta(hours=23, minutes=59)
    log = lambda s: print(s, file=sys.stderr)
    cat = load_catalogue(a.data)

    if not a.offline:
        log("Downloading market listings...")
        recs = []
        fp, fk = Fetcher("Polymarket", log), Fetcher("Kalshi", log)
        for e in fetch_polymarket(a.backfill, a.max_pages, log, fp):
            recs += pm_records(e, now)
        for e in fetch_kalshi(a.kalshi_pages, log, fk):
            recs += kalshi_records(e, now)
        log(f"  {len(recs)} markets match the topics")
        cat = merge(cat, recs, now)
        save_catalogue(a.data, cat)
        write_snapshots(a.data, recs, now.date().isoformat())
        save_run(a.data, now, {"polymarket": fp.summary(), "kalshi": fk.summary()})
    elif not cat:
        sys.exit(f"No cache in {a.data}/ yet: run once without --offline.")
    n = len(cat)
    cat = retag(cat)
    if len(cat) < n:
        log(f"  {n - len(cat)} cached markets no longer match the topics and were dropped")
        save_catalogue(a.data, cat)

    if a.now:  # looking back: ignore markets created later
        cat = {k: v for k, v in cat.items() if (parse_ts(v.get("created")) or now) <= now}
    run = load_run(a.data)
    hist = load_snapshots(a.data)
    report = analyse(cat, hist, load_events(a.events), now, a.new_days, lookback=bool(a.now), run=run)
    with open(f"{a.out_prefix}_report_full.txt", "w", encoding="utf-8") as fh:
        fh.write(report)
    write_csv(cat, f"{a.out_prefix}_markets.csv")
    if a.now:   # looking back: the brief compares current prices, so only the full report applies
        print(report)
    else:
        short = brief(cat, hist, now, run, load_watchlist(a.watchlist))
        with open(f"{a.out_prefix}_report.txt", "w", encoding="utf-8") as fh:
            fh.write(short)
        print(report if a.full else short)
    if not a.offline and any(st["state"] != "ok" for st in (run.get("status") or {}).values()):
        sys.exit(2)   # report written, but a download failed: lets cron or a wrapper notice


if __name__ == "__main__":
    main()
