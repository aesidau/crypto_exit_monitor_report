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

After each download it also:

  TIMES THE BIG MOVES  For watchlist and attention markets whose price moved 10
                points or more since the previous download or in the past day, it finds the minute
                the move began (the first price a quarter of the way there, and
                at least 3 points). Kalshi: from its anonymous public trade feed,
                which also gives the first trade of the window. Polymarket: from
                its minute price history. Compare each start with the first public
                trace of the news.
  WATCHES AI LABS' MATHS REPOSITORIES  Lists pushes, new branches, pull requests
                and commits since the previous download in the GitHub repositories
                in pm_repos.csv (repo,label), with UTC times, and counts new stars.
                A push there can be the first public trace of a lab's result:
                OpenAI's Birch and Swinnerton-Dyer proof was committed to
                openai/math 42 minutes before the first post about it on X.
                Commits that were pushed and later replaced drop out of the commit
                list; only the event feed (300 events at most) shows their push.

--timeline KEY --from TIME [--to TIME] prints one market's minute prices (Kalshi:
its anonymous trades) and stops, for checking a move by hand.

While it downloads, a status line shows requests done and data received (in a terminal only).
It changes only when data arrives or a request finishes. A full Kalshi scan takes a couple of
minutes; the "of about N" is how many requests the last complete run needed.

Aggregate and anonymous only: market listings, prices, volumes and Kalshi's
anonymous trade feed (no account fields). It never fetches order books or
account data, and doesn't use Polymarket's trade feed, which names each
trader's wallet. The creator address Polymarket includes in market listings
is not stored.

Free data, no keys: Polymarket Gamma API and v2 data API (price history),
Kalshi public API, GitHub REST API (set GITHUB_TOKEN for a higher rate limit).

Usage (Python 3.8+, standard library only):
    python3 pm_discover.py --events events.csv               # daily update and report
    python3 pm_discover.py --backfill --events events.csv    # first run: also fetch closed Polymarket markets
    python3 pm_discover.py --offline --events events.csv     # re-report from the cache
    python3 pm_discover.py --offline --now 2026-11-30        # new markets and bursts as of a past day
    python3 pm_discover.py --timeline kalshi:KXBIRCHSWINN-32-27JAN01 --from 2026-12-20T00:30 --to 2026-12-20T01:30

If the --events file doesn't exist, the script stops before downloading and
says so.

Prints a short brief (also written to pm_report.txt): new markets since the previous
download, one line per event; a watchlist of key markets from pm_watchlist.csv with the
change since the previous download; the busiest attention markets with real money in
them; and any burst this week. The full report goes to pm_report_full.txt (--full prints
it). pm_watchlist.csv has columns label,platform,match: a market is found by looking for
the match text in its question, case ignored (platform blank = either).

Writes pm_report.txt, pm_report_full.txt and pm_markets.csv; caches pm_data/timing.json,
pm_data/repos.json, pm_data/prev_prices.json (prices at the previous download), pm_data/markets.json,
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
in name resolution" ([Errno -3]) is different: a passing resolver glitch. Each
site's address is looked up once and remembered for the run, and a first lookup
that fails this way is tried up to 5 times, so it should rarely cost a request.
"""
import argparse
import atexit
import csv
import gzip
import http.client
import json
import os
import re
import shutil
import socket
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

GAMMA = "https://gamma-api.polymarket.com"
KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
PM_DATA = "https://data-api.polymarket.com/v2"   # price history (the old clob prices-history route answers 410)
GITHUB = "https://api.github.com"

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
# Volume limits below are dollars on Polymarket and contracts on Kalshi (its API has no dollar volume).
SPIKE_MIN_VOL = 1000.0
MOVE_POINTS = 0.10     # one-day price move that counts as attention
MOVE_MIN_VOL = 100.0
BRIEF_ATTENTION = 8       # the brief lists at most this many attention markets...
BRIEF_MIN_VOLUME = 5000.0 # ...with at least this much traded in total (tiny markets are noise)
WATCH_THIN = 100.0        # watchlist markets with less than this traded in 24 hours are marked thin
TIMING_MAX = 8            # at most this many big movers get a minute-level timing check per download
TIMING_STEP = 0.03        # a move "began" at the first minute the price was this far from its starting level...
TIMING_FRACTION = 0.25    # ...or this fraction of the whole move, whichever is larger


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


def amount(platform, x):
    """A volume in the platform's own unit: dollars on Polymarket, contracts on Kalshi. A Kalshi contract
    pays $1 if it wins and costs its price, so 1,000 contracts at 2 cents is about $20, not $1,000."""
    return money(x) if platform != "kalshi" or x is None else money(x)[1:] + " ct"


def prob(x):
    return "?" if x is None else f"{100 * x:.1f}%"


class Progress:
    """One status line on stderr, driven only by real progress: it is redrawn when data arrives or a
    request finishes or fails, never by a timer. If it stops changing, nothing is arriving.
    Terminal only: nothing extra goes to cron logs or redirected output."""
    BAR = 10

    def __init__(self):
        self.on = sys.stderr.isatty() and os.environ.get("TERM") != "dumb"
        self.drawn = ""
        self.begin("")

    def begin(self, name, expect=None):
        """Start a stage. expect: requests the last complete run needed (an estimate), or None."""
        self.name, self.expect, self.done, self.bytes, self.note = name, expect, 0, 0, ""

    def received(self, n):
        self.bytes += n
        self.draw()

    def finished(self, note=""):
        self.done += 1
        self.note = note
        self.draw()

    def draw(self):
        if not (self.on and self.name):
            return
        bar = of = ""
        if self.expect and self.done <= self.expect:
            k = self.BAR * self.done // self.expect
            bar, of = f"[{'#' * k}{'.' * (self.BAR - k)}] ", f" of about {self.expect}"
        line = f"  {self.name}: {bar}{self.done}{of} requests"
        line = (line + (f"; {self.note}" if self.note else f", {self.bytes / 1e6:.1f} MB"))[:shutil.get_terminal_size().columns - 1]
        if line != self.drawn:
            sys.stderr.write("\r\x1b[K" + line)
            sys.stderr.flush()
            self.drawn = line

    def clear(self):
        if self.drawn:
            sys.stderr.write("\r\x1b[K")
            sys.stderr.flush()
            self.drawn = ""

    def log(self, s):
        self.clear()
        print(s, file=sys.stderr)


PROGRESS = Progress()
atexit.register(PROGRESS.clear)


HEADERS = [
    {"User-Agent": "pm_discover/1.1", "Accept": "application/json"},
    # some endpoints answer 406 to the first set; fall back to plain browser-style headers
    {"User-Agent": "Mozilla/5.0 (compatible; pm_discover/1.1)", "Accept": "*/*"},
]


class NameCache:
    """Remembers each site's address for the length of a run. Without it every request looks the name up
    again (over 100 times a run), so a brief resolver glitch fails a request. After a failed connection
    the name is looked up afresh, and the remembered address is used only if that lookup fails."""

    def __init__(self):
        self.lookup, self.known, self.recheck = socket.getaddrinfo, {}, set()

    def __call__(self, *args, **kw):
        key = (args, tuple(sorted(kw.items())))
        if key in self.known and key not in self.recheck:
            return self.known[key]
        try:
            self.known[key] = self.lookup(*args, **kw)
        except socket.gaierror:
            if key not in self.known:
                raise
        self.recheck.discard(key)
        return self.known[key]

    def connection_failed(self):
        self.recheck = set(self.known)


NAMES = NameCache()
socket.getaddrinfo = NAMES   # used by urllib for every connection
LOOKUP_TRIES = 5             # a temporary lookup failure gets more tries than other errors


def get_json(url, tries=3):
    h = 0
    for k in range(max(tries, LOOKUP_TRIES) + 1):
        hd = {**HEADERS[h], "Accept-Encoding": "gzip"}   # Kalshi's full listing is ~320 MB plain, ~20 MB gzipped
        if url.startswith(GITHUB) and os.environ.get("GITHUB_TOKEN"):
            hd["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
        req = urllib.request.Request(url, headers=hd)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                parts = []
                while True:   # in pieces, so the status line follows the data as it arrives
                    part = r.read1(65536)
                    if not part:
                        break
                    parts.append(part)
                    PROGRESS.received(len(part))
                body = b"".join(parts)
                if r.length:   # the connection closed before the whole reply arrived
                    raise http.client.IncompleteRead(body, r.length)
                if r.headers.get("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
                return json.loads(body.decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 406 and h + 1 < len(HEADERS):
                h += 1
                continue
            if e.code in (429, 500, 502, 503, 504) and k + 1 < tries:
                time.sleep(2 * (k + 1))
                continue
            raise
        except (OSError, EOFError, http.client.HTTPException, ValueError) as e:
            # no connection, or one dropped part-way through a reply (reset, timeout, cut-off body)
            why = getattr(e, "reason", e)
            if isinstance(why, socket.gaierror):
                limit = LOOKUP_TRIES if why.errno == socket.EAI_AGAIN else tries
            else:
                limit = tries
                NAMES.connection_failed()
            if k + 1 < limit:
                time.sleep(2 * (k + 1))
                continue
            raise
    return None


class Fetcher:
    """Counts requests for one platform and stops after repeated network failures."""
    GIVE_UP_AFTER = 3   # network failures in a row (DNS, connection, timeout)

    def __init__(self, name, log, expect=None):
        self.name, self.log = name, log
        PROGRESS.begin(name, expect)
        self.requests = self.failed = self.streak = 0
        self.abandoned = False

    def get(self, url, what, if_missing=None):
        """if_missing: what to return for a 404 that is an expected answer, not a failure."""
        self.requests += 1
        if self.abandoned:
            self.failed += 1
            return None
        try:
            d = get_json(url)
            self.streak = 0
            PROGRESS.finished()
            return d
        except urllib.error.HTTPError as ex:   # the server answered: not a network outage
            if ex.code == 404 and if_missing is not None:
                self.streak = 0
                PROGRESS.finished()
                return if_missing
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
            "token": str((_jlist(m.get("clobTokenIds")) or [""])[0]),   # Yes token, for price history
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
            "token": m.get("ticker") or "",
        })
    return out


def fetch_kalshi(max_pages, log, f, known=()):
    events, cursor = [], ""
    for page in range(1, max_pages + 1):
        params = {"status": "open", "limit": 200, "with_nested_markets": "true"}
        if cursor:
            params["cursor"] = cursor
        url, d = f"{KALSHI}/events?" + urllib.parse.urlencode(params), None
        bad = 0
        for wait in (0, 10, 30):   # one bad page must not lose every page after it: retry the same cursor
            if wait:
                PROGRESS.finished(f"page {page} failed, retry in {wait}s")
            time.sleep(wait)
            before = f.failed
            d = f.get(url, f"events page {page}")
            if d is not None:
                f.failed -= bad   # recovered: nothing was lost, so don't report a partial download
                break
            bad += f.failed - before
            if f.abandoned:
                break
        if d is None:
            log(f"  Kalshi: scan stopped at page {page}; new markets on later pages are missed")
            break
        events += (d or {}).get("events") or []
        cursor = (d or {}).get("cursor") or ""
        if not cursor:
            break
        time.sleep(0.1)
    log(f"  Kalshi: {len(events)} open events returned")
    # known events the scan didn't return: missed by a failure, or no longer open (settled markets
    # drop out of the open list, and would otherwise stay "open" in the cache at their last price)
    got = {e.get("event_ticker") for e in events}
    f.streak, f.abandoned = 0, False   # one dead page isn't an outage: give the direct lookups their own chance
    for tick in sorted(set(known) - got):
        d = f.get(f"{KALSHI}/events/{urllib.parse.quote(tick)}?with_nested_markets=true", f"event {tick}")
        e = (d or {}).get("event")
        if e:
            e["markets"] = e.get("markets") or d.get("markets") or []
            events.append(e)
        time.sleep(0.1)
    return events


# ---------- timing: when did a move begin? ----------
# Prices, volumes and anonymous trades only. Kalshi's public trade feed has no account
# fields. Polymarket's trade feed carries each trader's wallet, so it is not used here:
# Polymarket timings come from its minute price history.

def _unix(dt):
    return int(dt.timestamp())


def price_path(r, start, end, f):
    """[(time, Yes price, contracts or None)] for one market between start and end, oldest first.
    Kalshi: every anonymous trade. Polymarket: one price a minute. None if it can't be fetched."""
    tok = r.get("token")
    if r["platform"] == "kalshi":
        tok = tok or r.get("market_id")
        out, cursor = [], ""
        for _ in range(20):
            q = {"ticker": tok, "min_ts": _unix(start), "max_ts": _unix(end), "limit": 1000}
            if cursor:
                q["cursor"] = cursor
            d = f.get(f"{KALSHI}/markets/trades?" + urllib.parse.urlencode(q), "trades")
            if d is None:
                return None
            for t in d.get("trades") or []:
                pr = num(t.get("yes_price_dollars"))
                if pr is None and num(t.get("yes_price")) is not None:
                    pr = num(t.get("yes_price")) / 100
                out.append((parse_ts(t.get("created_time")), pr, num(t.get("count_fp") or t.get("count"))))
            cursor = d.get("cursor") or ""
            if not cursor:
                break
        out.reverse()   # the feed is newest first; keep its order within a second
        return sorted((x for x in out if x[0] and x[1] is not None), key=lambda x: x[0])
    if not tok:   # cached before tokens were stored: look the market up
        m = f.get(f"{GAMMA}/markets/{r.get('market_id')}", "market")
        tok = str((_jlist((m or {}).get("clobTokenIds")) or [""])[0])
        if not tok:
            return None
    out, cursor = [], ""
    for _ in range(20):
        q = {"token_id": tok, "start": _unix(start), "end": _unix(end), "bucket_seconds": 60}
        if cursor:
            q["cursor"] = cursor
        d = f.get(f"{PM_DATA}/prices-history?" + urllib.parse.urlencode(q), "price history")
        if d is None:
            return None
        for x in d.get("data") or []:
            if num(x.get("price")) is not None:
                out.append((datetime.fromtimestamp(int(x["timestamp"]), timezone.utc), num(x["price"]), None))
        cursor = ((d.get("pagination") or {}).get("next_cursor")) or ""
        if not cursor:
            break
    return sorted(out)


def move_began(path, base, final):
    """First point at which the price had gone a quarter of the way (at least 3 points) from base
    towards final. Returns (time, price) or None."""
    if not path or base is None or final is None or abs(final - base) < MOVE_POINTS:
        return None
    sign = 1 if final > base else -1
    step = max(TIMING_STEP, TIMING_FRACTION * abs(final - base))
    for t, p, _ in path:
        if (p - base) * sign >= step:
            return t, p
    return None


def prev_price(r, hist, since, prev, today):
    """Yes price at the previous download. Snapshots keep one row per UTC day, so a second download
    on the same day overwrites the first: prev_prices.json, saved just before each download, holds
    the exact previous prices. Falls back to the last snapshot from an earlier day."""
    if prev and since and prev.get("time") == iso(since) and r["key"] in (prev.get("prices") or {}):
        return prev["prices"][r["key"]]
    if since:
        day = min(since.date(), today - timedelta(days=1)).isoformat()
        old = [x for x in hist.get(r["key"], []) if x[0] <= day and x[2] is not None]
        if old:
            return old[-1][2]
    return None


def _base_price(r, hist, since, prev, now):
    """Starting price and its time for the timing check: the previous download's price or the price a
    day ago, whichever gives the bigger move. (None, None) if neither is known."""
    cands = []
    if since:
        cands.append((prev_price(r, hist, since, prev, now.date()), since))
    if r.get("price") is not None and r.get("change_1d") is not None:
        cands.append((r["price"] - r["change_1d"], now - timedelta(days=1)))
    cands = [c for c in cands if c[0] is not None]
    if not cands or r.get("price") is None:
        return None, None
    return max(cands, key=lambda c: abs(r["price"] - c[0]))


def timing_checks(cat, hist, now, run, watch, f, log, prev=None):
    """Minute-level timing for the biggest movers among watchlist and attention markets
    (moved 10+ points since the previous download or in the past day)."""
    recs = list(cat.values())
    _prepare(recs, run)
    since = parse_ts((run or {}).get("prev_time"))
    start = min(since, now - timedelta(days=1)) if since else now - timedelta(days=1)
    start = max(start, now - timedelta(days=3))
    cands = {}
    for w in watch or []:
        plat, m = (w.get("platform") or "").strip().lower(), w["match"].strip().lower()
        rs = [r for r in recs if m in (r.get("question") or "").lower() and (not plat or r["platform"] == plat)]
        if rs:
            r = max(rs, key=lambda r: r.get("volume") or 0)
            cands[r["key"]] = r
    for r, _ in attention(recs, hist, now):
        if (r.get("volume") or 0) >= BRIEF_MIN_VOLUME:
            cands[r["key"]] = r
    movers = []
    for r in cands.values():
        if r.get("closed") or r["_stale"] or r.get("price") is None:
            continue
        base, base_t = _base_price(r, hist, since, prev, now)
        if base is not None and abs(r["price"] - base) >= MOVE_POINTS:
            movers.append((abs(r["price"] - base), r, base, base_t))
    movers.sort(key=lambda x: -x[0])
    out = []
    for _, r, base, base_t in movers[:TIMING_MAX]:
        path = price_path(r, start, now, f)
        item = {"key": r["key"], "platform": r["platform"], "question": r["question"],
                "base": base, "price": r["price"], "from": iso(base_t)}
        if path is None:
            item["error"] = "price history not available"
        else:
            if r["platform"] == "kalshi":
                # a thin book can leave a starting price set by one sweep: test it against the trades before it
                pre = [p for t, p, _ in path if t <= base_t][-9:]
                if pre and abs(statistics.median(pre) - base) >= MOVE_POINTS:
                    item["base_was"], base = base, statistics.median(pre)
                    item["base"] = base
            path = [x for x in path if x[0] > base_t]   # the move can only begin after its starting price
            if abs(r["price"] - base) < MOVE_POINTS:
                item["no_move"] = True
            b = None if item.get("no_move") else move_began(path, base, r["price"])
            item["began"] = iso(b[0]) if b else None
            item["began_price"] = b[1] if b else None
            if r["platform"] == "kalshi" and path:
                item["first_trade"] = iso(path[0][0])
                item["trades"] = len(path)
            if r["platform"] == "kalshi" and path:
                # a thin book can leave a last price set by one sweep: compare with recent trades
                recent = statistics.median(p for _, p, _ in path[-9:])
                if abs(recent - r["price"]) >= MOVE_POINTS:
                    item["recent_median"] = recent
        out.append(item)
        time.sleep(0.1)
    _cleanup(recs)
    log(f"  timing: {len(out)} big movers checked")
    return out


# ---------- AI labs' public maths repositories ----------

def load_repos(path):
    """pm_repos.csv: repo (owner/name), label. Lines starting with # are comments."""
    if not path or not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        rows = [ln for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
    return [x for x in csv.DictReader(rows) if (x.get("repo") or "").strip()]


def fetch_repos(repos, since, now, f):
    """Activity since `since` in each repository: pushes and new branches (from the events feed,
    timed when GitHub received them), pull requests opened and merged, and commits on the default
    branch (timed by the committer's own clock). Also counts new stars."""
    since = since or now - timedelta(days=2)
    out = {}
    for row in repos:
        repo = row["repo"].strip()
        items, stars, ok, evs, cut = [], 0, True, [], False
        for page in (1, 2, 3):   # GitHub serves at most 300 recent events
            d = f.get(f"{GITHUB}/repos/{repo}/events?per_page=100&page={page}", repo + " events")
            if d is None:
                ok = False
                break
            evs += d
            if len(d) < 100 or (parse_ts(d[-1].get("created_at")) or now) <= since:
                break
        else:
            cut = True   # still inside the window after 300 events: older activity is missing
        for e in evs:
            t = parse_ts(e.get("created_at"))
            if not t or t <= since:
                continue
            pl, kind = e.get("payload") or {}, e.get("type")
            if kind == "WatchEvent":
                stars += 1
            elif kind == "PushEvent":
                items.append({"time": iso(t), "kind": "push",
                              "text": f"{(pl.get('ref') or '').replace('refs/heads/', '')}"
                                      f" ({pl.get('size') or len(pl.get('commits') or [])} commits)"})
            elif kind == "CreateEvent":
                items.append({"time": iso(t), "kind": "new " + (pl.get("ref_type") or "ref"),
                              "text": pl.get("ref") or ""})
            elif kind == "ReleaseEvent":
                items.append({"time": iso(t), "kind": "release", "text": (pl.get("release") or {}).get("name") or ""})
        # pull requests from their own list (the event feed can be crowded out by stars).
        # GitHub answers 404 if a repository has them turned off; if its events couldn't be read
        # either, the repository itself may be missing, so then a 404 still counts as a failure.
        prs = f.get(f"{GITHUB}/repos/{repo}/pulls?state=all&sort=updated&direction=desc&per_page=30",
                    repo + " pull requests", if_missing=[] if ok else None)
        if prs is None:
            ok = False
        for pr in prs or []:
            for field, act in (("created_at", "PR opened"), ("merged_at", "PR merged")):
                t = parse_ts(pr.get(field))
                if t and t > since:
                    items.append({"time": iso(t), "kind": act, "text": f"#{pr.get('number')} {pr.get('title') or ''}"})
        cs = f.get(f"{GITHUB}/repos/{repo}/commits?" + urllib.parse.urlencode({"since": iso(since), "per_page": 30}),
                   repo + " commits")
        if cs is None:
            ok = False
        for c in cs or []:
            cm = c.get("commit") or {}
            t = parse_ts((cm.get("committer") or {}).get("date"))
            items.append({"time": iso(t), "kind": "commit",
                          "text": f"{(c.get('sha') or '')[:8]} {(cm.get('message') or '').splitlines()[0][:80] if cm.get('message') else ''}"})
        items.sort(key=lambda x: x["time"] or "")
        out[repo] = {"label": (row.get("label") or "").strip(), "since": iso(since), "ok": ok,
                     "items": items, "new_stars": stars, "events_cut": cut}
        time.sleep(0.2)
    return out


def _save_json(d, name, obj):
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with open(p + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)
    os.replace(p + ".tmp", p)


def _load_json(d, name):
    p = os.path.join(d, name)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return None


def print_timeline(cat, key, start, end, log):
    """--timeline: a market's prices (and, on Kalshi, its anonymous trades) between two times."""
    r = cat.get(key)
    if not r:
        m = [k for k in cat if key.lower() in k.lower()]
        if len(m) != 1:
            sys.exit(f"Market {key!r} not in the cache" + (f"; matches: {', '.join(m[:10])}" if m else "")
                     + ". Use the key from pm_markets.csv, e.g. kalshi:TICKER or polymarket:ID.")
        r = cat[m[0]]
    f = Fetcher(r["platform"], log)
    path = price_path(r, start, end, f)
    PROGRESS.clear()
    if path is None:
        sys.exit("Price history not available (see the messages above).")
    print(f"{r['key']}  {r['question']}")
    unit = "anonymous trades" if r["platform"] == "kalshi" else "minute prices (changes only)"
    print(f"{fmt_ts(start)} to {fmt_ts(end)} UTC: {len(path)} {unit}")
    last = None
    for t, p, n in path:
        if r["platform"] == "kalshi":
            print(f"  {t.strftime('%Y-%m-%d %H:%M:%S')}  {prob(p):>6}  {n:g} contracts" if n is not None
                  else f"  {t.strftime('%Y-%m-%d %H:%M:%S')}  {prob(p):>6}")
        elif p != last:
            print(f"  {t.strftime('%Y-%m-%d %H:%M')}  {prob(p):>6}")
        last = p


# ---------- cache ----------

FIELDS = ["key", "platform", "topics", "created", "end", "closed", "event_id", "event_title",
          "market_id", "question", "outcome", "price", "change_1d", "volume", "volume_24h",
          "first_seen", "last_seen", "url", "token"]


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
                reasons.append(f"24h volume {amount(r['platform'], v24)} vs usual {amount(r['platform'], usual)}/day")
        h = [x for x in hist.get(r["key"], []) if x[0] < today.isoformat() and x[1] is not None]
        if v24 is not None and len(h) >= 7:
            med = statistics.median(x[1] for x in h[-30:])
            if v24 >= SPIKE_MIN_VOL and v24 >= SPIKE_MULT * max(med, 1.0):
                reasons.append(f"24h volume {amount(r['platform'], v24)} vs median {amount(r['platform'], med)} in {len(h[-30:])} snapshots")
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


def _short(t):
    x = parse_ts(t)
    return x.strftime("%d %b %H:%M:%S").lstrip("0") if x else "-"


def extra_sections(timing, repos, run, brief_mode=True):
    """Lines for the timing checks and the repository watcher saved by the latest download."""
    L = []
    run_time = (run or {}).get("time")
    if timing and timing.get("run") == run_time:
        items = timing.get("items") or []
        L += ["", "When the big moves began (watchlist and attention markets that moved 10+ points since the"
                  " previous download or in a day;", "  compare each start with the first public trace: GitHub push, HN post,"
                  " X post ID):" + ("" if items else " none")]
        for it in items:
            L.append(f"  {it['platform']:10} {it['question'][:95]}")
            if it.get("error"):
                L.append(f"      {prob(it['base'])} -> {prob(it['price'])}; {it['error']}")
                continue
            if it.get("no_move"):
                L.append(f"      {prob(it['base_was'])} -> {prob(it['price'])}: no real move. The starting price came from"
                         f" one order sweeping a thin book; trades before it were around {prob(it['base'])}")
                continue
            began = (f"began {_short(it['began'])} UTC (at {prob(it['began_price'])})" if it.get("began")
                     else f"no clear start after {_short(it['from'])} UTC (it may have begun earlier)")
            extra = ""
            if it.get("first_trade"):
                extra = f"; first trade after {_short(it['from'])}: {_short(it['first_trade'])} ({it['trades']} trades)"
            L.append(f"      {prob(it['base'])} -> {prob(it['price'])}; {began}{extra}")
            if it.get("base_was") is not None:
                L.append(f"      (starting price {prob(it['base_was'])} came from one sweep of a thin book;"
                         f" trades before it were around {prob(it['base'])})")
            if it.get("recent_median") is not None:
                L.append(f"      CAUTION: the last 9 trades' median is {prob(it['recent_median'])}: the last price"
                         " probably came from one order sweeping a thin book")
        if items:
            L.append("      Minute detail: python3 pm_discover.py --timeline KEY --from TIME --to TIME"
                     " (keys in pm_markets.csv)")
    if repos and repos.get("run") == run_time:
        data = repos.get("repos") or {}
        if data:
            any_since = next(iter(data.values())).get("since")
            L += ["", f"AI labs' maths repositories since {_short(any_since)} UTC (pushes, branches and PRs are"
                      " timed by GitHub; commits by the committer's clock):"]
        for repo, d in data.items():
            name = repo + (f" ({d['label']})" if d.get("label") else "")
            stars = (f"; {d['new_stars']}{'+' if d.get('events_cut') else ''} new stars"
                     if d.get("new_stars") else "")
            if d.get("events_cut"):
                stars += "; GitHub's event feed (300 events) didn't reach back to the start, so early pushes may be missing"
            fail = "" if d.get("ok", True) else " [download incomplete]"
            its = d.get("items") or []
            if not its:
                L.append(f"  {name}: nothing new{stars}{fail}")
                continue
            L.append(f"  {name}: {len(its)} items{stars}{fail}")
            shown = its[:6] if brief_mode else its
            for it in shown:
                L.append(f"      {_short(it['time'])}  {it['kind']:14} {it['text'][:80]}")
            if len(its) > len(shown):
                L.append(f"      ... and {len(its) - len(shown)} more (full report)")
    return L


def brief(cat, hist, now, run, watch, extra=None, prev=None):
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
            B.append(f"      {len(rs)} contract{'s' if len(rs) > 1 else ''}, Yes {pr}, volume {amount(plat, vol)}")
    else:
        B.append("New markets: no earlier download recorded yet.")

    # watchlist
    B.append("")
    if watch is None:
        B.append("Watchlist: none (list markets in pm_watchlist.csv)")
    else:
        B.append(f"Watchlist (Yes price; change since the previous download; 24h volume; "
                 f"thin = under {money(WATCH_THIN)} or {WATCH_THIN:.0f} ct traded in 24h, so the price says little;")
        B.append("  ct = Kalshi contracts, not dollars: each pays $1 if it wins and costs its price):")
        for w in watch:
            plat, m = (w.get("platform") or "").strip().lower(), w["match"].strip().lower()
            rs = [r for r in recs if m in (r.get("question") or "").lower() and (not plat or r["platform"] == plat)]
            label = (w.get("label") or w["match"]).strip()
            if not rs:
                B.append(f"  {label[:48]:48}  not found")
                continue
            r = max(rs, key=lambda r: r.get("volume") or 0)
            ch = ""
            old = prev_price(r, hist, since, prev, now.date())
            if old is not None and r.get("price") is not None:
                ch = f"{100 * (r['price'] - old):+5.1f}"
            tag = " (closed)" if r.get("closed") else (" [old]" if r["_stale"] else "")
            if not r.get("closed") and r.get("volume_24h") is not None and r["volume_24h"] < WATCH_THIN:
                tag += " thin"
            B.append(f"  {label[:48]:48} {prob(r.get('price')):>6} {ch:>6}  {amount(r['platform'], r.get('volume_24h')):>9}{tag}")

    # attention, filtered to markets with real money in them
    att = [(r, why) for r, why in attention(recs, hist, now) if (r.get("volume") or 0) >= BRIEF_MIN_VOLUME]
    B += ["", f"Attention (markets with {money(BRIEF_MIN_VOLUME)}+ or {BRIEF_MIN_VOLUME:,.0f}+ ct traded; top {BRIEF_ATTENTION} by 24h volume):"
              + ("" if att else " none")]
    for r, why in att[:BRIEF_ATTENTION]:
        B.append(f"  {r['platform']:10} {r['question'][:95]}")
        B.append(f"      Yes {prob(r['price'])}; " + "; ".join(why))

    _, _, bursts = weekly_bursts(recs, now)
    this_week = week_start(now.date())
    cur = [b for b in bursts if b[0] == this_week]
    if cur:
        B += ["", "Bursts this week: " + "; ".join(f"{t} {c} new events (median {med:g})" for _, t, c, med in cur)]
    B += extra or []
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
        L.append(f"      {r['outcome']} {prob(r['price'])}, volume {amount(r['platform'], r['volume'])}"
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
    L += ["", "4. LARGEST OPEN MARKETS BY TOPIC (top 3 by total volume; ct = Kalshi contracts, not dollars)"]
    for t in TOPICS:
        rs = sorted((r for r in recs if not r.get("closed") and t in r["topics"].split(";")),
                    key=lambda r: -(r.get("volume") or 0))[:3]
        L.append(f"   {t}:" + ("" if rs else " none"))
        for r in rs:
            ch = r.get("change_1d")
            L.append(f"      {r['outcome']} {prob(r['price']):>6}"
                     + (f" ({100 * ch:+.1f} 1d)" if ch is not None else "")
                     + f"  vol {amount(r['platform'], r.get('volume'))}, 24h {amount(r['platform'], r.get('volume_24h'))}"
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
    ap.add_argument("--repos", default="pm_repos.csv",
                    help="CSV of AI labs' public maths repositories to watch (repo,label); default pm_repos.csv")
    ap.add_argument("--timeline", metavar="KEY",
                    help="print one market's minute prices (Kalshi: anonymous trades) between --from and --to, then stop")
    ap.add_argument("--from", dest="t_from", help="start of --timeline (UTC, e.g. 2026-12-20T00:00)")
    ap.add_argument("--to", dest="t_to", help="end of --timeline (UTC; default now)")
    a = ap.parse_args()
    if a.events and not os.path.isfile(a.events):
        sys.exit(f"Events file not found: {a.events!r}. Check the name, or leave out --events. Nothing was downloaded.")

    now = parse_ts(a.now) if a.now else datetime.now(timezone.utc).replace(microsecond=0)
    if a.now and len(a.now) <= 10:
        now = now + timedelta(hours=23, minutes=59)
    log = PROGRESS.log
    cat = load_catalogue(a.data)

    if a.timeline:
        if not a.t_from:
            sys.exit("--timeline needs --from (UTC), e.g. --from 2026-12-20T00:00")
        end = parse_ts(a.t_to) if a.t_to else datetime.now(timezone.utc)
        print_timeline(cat, a.timeline, parse_ts(a.t_from), end, log)
        return

    if not a.offline:
        log("Downloading market listings...")
        recs = []
        last = load_run(a.data).get("status") or {}

        def expect(name):   # how many requests the last run needed, if it was complete
            return last[name]["requests"] if (last.get(name) or {}).get("state") == "ok" else None
        fp = Fetcher("Polymarket", log, None if a.backfill else expect("polymarket"))
        for e in fetch_polymarket(a.backfill, a.max_pages, log, fp):
            recs += pm_records(e, now)
        fk = Fetcher("Kalshi", log, expect("kalshi"))
        for e in fetch_kalshi(a.kalshi_pages, log, fk, known={
                r["event_id"] for r in cat.values()
                if r["platform"] == "kalshi" and not r.get("closed") and r.get("event_id")}):
            recs += kalshi_records(e, now)
        log(f"  {len(recs)} markets match the topics")
        old_run = load_run(a.data).get("time")
        if old_run:   # exact prices at the previous download (a same-day snapshot would overwrite them)
            _save_json(a.data, "prev_prices.json", {"time": old_run,
                       "prices": {k: v.get("price") for k, v in cat.items() if v.get("price") is not None}})
        cat = merge(cat, recs, now)
        save_catalogue(a.data, cat)
        write_snapshots(a.data, recs, now.date().isoformat())
        save_run(a.data, now, {"polymarket": fp.summary(), "kalshi": fk.summary()})
        run = load_run(a.data)
        fg = Fetcher("GitHub", log)
        repos = load_repos(a.repos)
        if repos:
            log(f"Checking {len(repos)} repositories...")
            _save_json(a.data, "repos.json", {"run": run["time"],
                       "repos": fetch_repos(repos, parse_ts(run.get("prev_time")), now, fg)})
        log("Timing the big moves...")
        ft = Fetcher("Timing", log)
        _save_json(a.data, "timing.json", {"run": run["time"], "items": timing_checks(
            retag(dict(cat)), load_snapshots(a.data), now, run, load_watchlist(a.watchlist), ft, log,
            prev=_load_json(a.data, "prev_prices.json"))})
        PROGRESS.clear()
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
    timing, repo_log = _load_json(a.data, "timing.json"), _load_json(a.data, "repos.json")
    if not a.now:
        report += "\n".join(extra_sections(timing, repo_log, run, brief_mode=False)) + "\n"
    with open(f"{a.out_prefix}_report_full.txt", "w", encoding="utf-8") as fh:
        fh.write(report)
    write_csv(cat, f"{a.out_prefix}_markets.csv")
    if a.now:   # looking back: the brief compares current prices, so only the full report applies
        print(report)
    else:
        short = brief(cat, hist, now, run, load_watchlist(a.watchlist), extra_sections(timing, repo_log, run),
                      prev=_load_json(a.data, "prev_prices.json"))
        with open(f"{a.out_prefix}_report.txt", "w", encoding="utf-8") as fh:
            fh.write(short)
        print(report if a.full else short)
    if not a.offline and any(st["state"] != "ok" for st in (run.get("status") or {}).values()):
        sys.exit(2)   # report written, but a download failed: lets cron or a wrapper notice


if __name__ == "__main__":
    main()
