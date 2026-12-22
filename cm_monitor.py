#!/usr/bin/env python3
"""
Free monitor for "type 2" exits from a signature algorithm
(Coin Metrics Community API, runs on a laptop).

Type 2 vulnerability: a public key is revealed whenever coins are spent, so
an attacker who can derive private keys within minutes could redirect any
transaction while it waits to be confirmed. Against that there is no safe
address on the affected chains; holders who believe it is coming have to
LEAVE the algorithm: sell those coins, or move value into assets secured by a
different algorithm.

What the monitor looks for, per signature family:
  CORE       the family's coins fall against the OTHER family's coins,
             across most members. Each coin's usual sensitivity to market
             swings (beta) is removed first, and families use their median
             coin, so ordinary rallies, crashes and one-coin surges cancel out.
             Checked two ways: a sharp one-day move, and a gradual exit
             summed over 14 days (insiders are likelier to move steadily).
  SUPPORTING heavier trading volume in that family; more on-chain activity
             across its chains; more coins deposited to exchanges (Bitcoin
             and Ethereum only), since an exit means selling, and coins held
             on an exchange are no longer signed with the owner's own keys.
  AGAINST    a matching rise in withdrawals to self-custody. That fits a
             type 1 response (moving to fresh addresses on the same chain)
             or general distrust of exchanges, not leaving the algorithm.

Ethereum (secp256k1 accounts, BLS12-381 validators) and XRP (either key
type) are watched on their own against both families, with their own fixed
thresholds, and are flagged only with supporting evidence.

ALL ELLIPTIC CURVES AT ONCE: the family test cancels out if secp256k1 and
Ed25519 are weakened together, and market adjustment treats a shared fall as
an ordinary crash. So broad falls of the elliptic-curve market itself (the
median of all coins above) are surfaced too, and rated by whether the coins
with no elliptic curves held up beyond their usual market sensitivity, plus
exchange deposits and trading volume. Most such falls are ordinary crashes:
list them in events.csv (scope "ec" or blank) to label them.

BITCOIN AGAINST ETHEREUM: both use secp256k1, so Bitcoin falling behind
Ethereum (each adjusted for market sensitivity) points to a worry about
Bitcoin itself, such as its dormant exposed-key coins or a slow upgrade,
rather than about the curve. The family test barely sees this, because a
family is its median coin. It is surfaced only when Bitcoin itself fell
beyond the market and accounts for at least half the gap, so Ethereum
rallying on its own news (ETF filings, say) is not counted. Rated with
Bitcoin's trading volume and exchange deposits; withdrawals to self-custody
count against. Label known news with events.csv scope "btc".

WATCH LEVEL: family and single-coin exit scores of 5.0 or more that are not
part of an episode are listed separately, with how often that happened in
the baseline. Big crashes often produce such scores, so they are a reason
to look, not an alarm; the calibrated thresholds still define an episode.

DESTINATION WATCH: QRL and Mochimo (hash-based signatures) and Abelian,
Quantus and Cellframe (lattice-based) use no elliptic curves on their own
chains. Their markets are tiny, so a
small group buying would show far more clearly than selling would in
Bitcoin. Inflows are flagged against the crypto market, need volume to
agree, and are checked for a family exit at the same time. Data: CoinGecko
free API (no key needed; a free Demo key speeds it up). Tiny coins also jump
on rumours and promotions, so treat a lone inflow as coin news.

Limits: prices move for many reasons, so add known news to events.csv. A
flag is a reason to look closer, not proof. Stablecoins on Ethereum or Tron
are still secp256k1, so an exit into them does not show as leaving it.

Usage (Python 3.8+, no extra packages; matplotlib optional for a chart):
    python3 cm_monitor.py                  # update data, analyse, report
    python3 cm_monitor.py --events events.csv
    python3 cm_monitor.py --offline        # re-analyse cached data only
    python3 cm_monitor.py --offline --dest-window 2026-09-28:2026-10-08
                                           # compare all destination coins over a span
    python3 cm_monitor.py --offline --calibrate   # tune thresholds once (see below)

Calibration: data before mid-May 2026 predates the AI-cryptanalysis concerns,
so any "exit" flagged there is a false alarm. --calibrate raises the family
thresholds together until that baseline produces about one family episode a
year (--target), saves them to cm_calibration.json, and later runs use them.
Ethereum's and XRP's thresholds are fixed (Z_WATCH, Z_WATCH_14) and don't
count towards the target; the report gives the rate with and without them.
Events are ignored while calibrating, so the result is not tuned to news
you already know about. Re-calibrate occasionally (e.g. every few months).

Output: a short brief is printed and written to cm_report.txt: data status, what changed
since the last download run (new, extended or re-rated episodes, new watch-level days, a big
change in the coins without elliptic curves), the last 7 days of one-day scores with Bitcoin's
and Ethereum's net exchange flows, 14-day scores of 3 or more, and open episodes. The full
report goes to cm_report_full.txt (--full prints it). The brief's memory of the last run is
cm_data/cm_brief_state.json, updated only by runs that download (not --offline).

Data is cached in ./cm_data, so later runs only download new days. Run it
daily (cron on Mac/Linux, Task Scheduler on Windows) and read cm_report.txt.
events.csv has columns: date,label[,scope]. The optional scope says which
episodes an event can explain, as ;-separated names: secp256k1, Ed25519, eth,
xrp, btc (Bitcoin against Ethereum), ec (the all-curve test), dest (the
destination coins), families (all but dest), or all.
Blank or missing means all. If the --events file doesn't exist, the script
stops before downloading and says so. Example: a lattice-only result gets scope "dest",
so it labels destination inflows without hiding elliptic-curve family exits.

Data: Coin Metrics Community API, free, Creative Commons licence.
"""
import argparse
import csv
import json
import math
import os
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta

BASE = "https://community-api.coinmetrics.io/v4"

FAMILIES = {
    "secp256k1": ["btc", "ltc", "doge", "bch", "dash", "zec", "trx", "bnb"],
    "Ed25519":   ["sol", "ada", "xlm", "algo", "near", "dot", "apt", "sui", "xtz"],
}
# Single coins watched on their own (no family basket)
WATCH = {
    "eth": "Ethereum (secp256k1 accounts, BLS12-381 validators)",
    "xrp": "XRP (secp256k1 or Ed25519 keys)",
}
ASSETS = [a for f in FAMILIES.values() for a in f] + list(WATCH)
FAMILY_OF = {a: f for f, xs in FAMILIES.items() for a in xs}
METRICS = ["PriceUSD", "volume_reported_spot_usd_1d", "AdrActCnt", "TxTfrCnt",
           "FlowInExNtv", "FlowOutExNtv", "SplyExNtv"]

WINDOW, MIN_PERIODS = 180, 60     # baseline: previous 180 days, at least 60
Z_SHARP = 4.0                     # one-day exit: robust z beyond this
Z_GRADUAL = 4.0                   # 14-day exit on price alone
Z_GRADUAL_SUPPORTED = 3.0         # 14-day exit backed by volume, activity or deposits
MIN_PERIODS_GRADUAL = 150         # 14-day sums overlap, so need a longer baseline
# Single watched coins (ETH, XRP): fixed, not scaled by --calibrate, and always need supporting evidence.
# Set on 22 Dec 2026 from the baseline: 14-day scores never passed 3.8 there, so that bar can be lower.
Z_WATCH = 6.8                     # one-day
Z_WATCH_14 = 4.5                  # 14-day
Z_FLOW = 3.0                      # exchange deposits/withdrawals: supporting level
Z_EC_DROP = 4.0                   # all-curve test: one-day fall of the elliptic-curve market (robust z)
Z_EC_DROP_14 = 3.0                # ... and the 14-day fall (14-day sums are smoother, so a lower bar)
Z_BTC = 4.0                       # Bitcoin against Ethereum: one-day or 14-day robust z, Bitcoin-led
# Display only (doesn't change any score or rating): from this date exchanges were moving their own
# Bitcoin to new cold-wallet addresses, which Coin Metrics counts as huge withdrawals and deposits.
FLOW_CAUTION = ("2026-12-10", "exchanges moving cold wallets (Upbit, Binance, Coinbase, Bitget)")
WATCH_LEVEL = 5.0                 # list family and single-coin exit scores from here if not part of an episode
Z_NONEC = 2.0                     # coins with no elliptic curves held up (or fell) beyond their beta
BREADTH = 0.6                     # share of a family's coins that must lag
MIN_MEMBERS = 3                   # family needs this many coins with data that day
GRADUAL_DAYS = 14                 # window for slow exits


# ------------------------------------------------------------------ fetching

_last_call = 0.0


def api_get(url):
    """GET JSON, pacing to the free limit (10 requests per 6 s), with retries."""
    global _last_call
    for attempt in range(6):
        wait = 0.7 - (time.time() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.time()
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(5 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:200]}")
        except urllib.error.URLError as e:
            if attempt == 5:
                raise RuntimeError(f"cannot reach Coin Metrics: {e.reason}")
            time.sleep(3)
    raise RuntimeError("rate-limited repeatedly")


def fetch_asset(asset, start):
    params = {
        "assets": asset, "metrics": ",".join(METRICS), "frequency": "1d",
        "start_time": start, "page_size": 10000, "paging_from": "start",
        "ignore_unsupported_errors": "true", "ignore_forbidden_errors": "true",
    }
    url = f"{BASE}/timeseries/asset-metrics?{urllib.parse.urlencode(params)}"
    rows = []
    while url:
        res = api_get(url)
        for r in res.get("data", []):
            rows.append({"day": r["time"][:10], **{m: r[m] for m in METRICS if r.get(m) is not None}})
        url = res.get("next_page_url")
    return rows


def cache_path(d, asset):
    return os.path.join(d, f"{asset}.csv")


def load_cache(d, asset):
    p = cache_path(d, asset)
    if not os.path.exists(p):
        return {}
    with open(p, newline="") as fh:
        return {r["day"]: {k: v for k, v in r.items() if k != "day" and v != ""} for r in csv.DictReader(fh)}


def save_cache(d, asset, data):
    with open(cache_path(d, asset), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["day"] + METRICS)
        for day in sorted(data):
            w.writerow([day] + [data[day].get(m, "") for m in METRICS])


def update(data_dir, start):
    os.makedirs(data_dir, exist_ok=True)
    for asset in ASSETS:
        cached = load_cache(data_dir, asset)
        # re-fetch the last few days too, in case of late revisions
        since = (date.fromisoformat(max(cached)) - timedelta(days=3)).isoformat() if cached else start
        try:
            rows = fetch_asset(asset, since)
        except RuntimeError as e:
            print(f"  {asset}: fetch failed ({e}); using cached data", file=sys.stderr)
            continue
        for r in rows:
            cached[r["day"]] = {k: v for k, v in r.items() if k != "day"}
        save_cache(data_dir, asset, cached)
        print(f"  {asset:5} {len(rows):5} rows fetched, latest {max(cached) if cached else '-'}")


# ------------------------------------------------------------------ destination coins (CoinGecko)

# Coins that rely only on post-quantum signatures, i.e. NOT on any elliptic
# curve. Someone who believed elliptic-curve cryptography was broken would
# have few places to go; these markets are tiny, so even modest buying shows.
#
# Quantus and Cellframe are added to test whether QRL's early-October 2026
# run-up was sector-wide. Two caveats, both shown in the report:
#   QTC  Quantus mainnet launched 9 Sep 2026; QTC trading opened around
#        6 Oct 2026 (first on near.com), so it has little or no history before
#        then. Its scores need 60 days of data, so early moves show only as raw
#        excess returns (marked *) in the window comparison.
#   CELL Cellframe's native chain uses NIST post-quantum signatures, but most
#        CELL trades as an ERC-20/BEP-20 token, i.e. still held under
#        secp256k1 keys. Buying it is a weaker "exit" signal than QRL.
# A CoinGecko id given here is used as-is; otherwise it is found by search.
DEST = [  # (symbol, search name, signature type, CoinGecko id or None)
    ("QRL", "Quantum Resistant Ledger", "hash-based (XMSS)", "quantum-resistant-ledger"),
    ("MCM", "Mochimo", "hash-based (WOTS+)", "mochimo"),
    ("ABEL", "Abelian", "lattice-based", "abelian"),
    ("QTC", "Quantus", "lattice-based (ML-DSA); trading from ~6 Oct 2026", "quantus"),
    ("CELL", "Cellframe", "lattice-based (Dilithium etc.); mostly traded as ERC-20/BEP-20", "cellframe"),
]
CG_BASE = "https://api.coingecko.com/api/v3"
_cg_last = 0.0


def cg_get(path, key=None):
    """CoinGecko GET. Without a key the free pool allows ~5 calls/min."""
    global _cg_last
    gap = 2.0 if key else 13.0
    url = CG_BASE + path
    for attempt in range(4):
        wait = gap - (time.time() - _cg_last)
        if wait > 0:
            time.sleep(wait)
        _cg_last = time.time()
        headers = {"Accept": "application/json"}
        if key:
            headers["x-cg-demo-api-key"] = key
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(30 * (attempt + 1))
                continue
            raise RuntimeError(f"CoinGecko HTTP {e.code}")
        except urllib.error.URLError as e:
            if attempt == 3:
                raise RuntimeError(f"cannot reach CoinGecko: {e.reason}")
            time.sleep(5)
    raise RuntimeError("CoinGecko rate limit")


def cg_resolve(data_dir, key):
    """Find CoinGecko ids for DEST coins (cached in cg_ids.json)."""
    p = os.path.join(data_dir, "cg_ids.json")
    ids = json.load(open(p)) if os.path.exists(p) else {}
    for sym, name, _, cid in DEST:
        if cid:
            ids[sym] = cid  # explicit id wins (avoids same-ticker tokens)
            continue
        if sym in ids:
            continue
        res = cg_get("/search?" + urllib.parse.urlencode({"query": name}), key)
        hits = [c for c in res.get("coins", []) if c.get("symbol", "").upper() == sym]
        if hits:
            ids[sym] = hits[0]["id"]
            print(f"  {sym}: CoinGecko id '{ids[sym]}' ({hits[0].get('name')})")
        else:
            print(f"  {sym}: not found on CoinGecko, skipped", file=sys.stderr)
    json.dump(ids, open(p, "w"), indent=1)
    return ids


def update_dest(data_dir, key=None):
    os.makedirs(data_dir, exist_ok=True)
    try:
        ids = cg_resolve(data_dir, key)
    except RuntimeError as e:
        print(f"  destination coins: {e}; using cached data", file=sys.stderr)
        return
    today = date.today()
    for sym, cid in ids.items():
        path = os.path.join(data_dir, f"dest_{sym.lower()}.csv")
        cached = {}
        if os.path.exists(path):
            with open(path, newline="") as fh:
                cached = {r["day"]: r for r in csv.DictReader(fh)}
        days_needed = 365 if not cached else min(365, (today - date.fromisoformat(max(cached))).days + 3)
        try:
            res = cg_get(f"/coins/{cid}/market_chart?vs_currency=usd&interval=daily&days={max(days_needed, 2)}", key)
        except RuntimeError as e:
            print(f"  {sym}: {e}; using cached data", file=sys.stderr)
            continue
        vols = {int(t): v for t, v in res.get("total_volumes", [])}
        for t, price in res.get("prices", []):
            t = int(t)
            if t % 86_400_000:  # keep only 00:00 UTC points = close of the previous day
                continue
            day = (date(1970, 1, 1) + timedelta(milliseconds=t) - timedelta(days=1)).isoformat()
            cached[day] = {"day": day, "price": price, "volume": vols.get(t, "")}
        with open(path, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["day", "price", "volume"])
            w.writeheader()
            for d in sorted(cached):
                w.writerow(cached[d])
        print(f"  {sym:5} {len(cached):4} days cached, latest {max(cached) if cached else '-'}")


Z_DEST = 6.0          # tiny coins jump on rumours: high bar, and volume must agree
Z_DEST_VOL = 2.0


def dest_relative(data_dir, days, market):
    """Each destination coin's daily move beyond what the market explains (beta-adjusted),
    for coins with enough history. Used by the all-curve test."""
    out = {}
    for sym, _, _, _ in DEST:
        path = os.path.join(data_dir, f"dest_{sym.lower()}.csv")
        if not os.path.exists(path):
            continue
        with open(path, newline="") as fh:
            data = {r["day"]: r for r in csv.DictReader(fh)}
        p = [num(data.get(d, {}).get("price")) for d in days]
        if sum(x is not None for x in p) < MIN_PERIODS:
            continue
        r = [None] + [math.log(p[i] / p[i - 1]) if p[i] and p[i - 1] else None for i in range(1, len(days))]
        b = rolling_beta(r, market)
        out[sym] = [r[i] - b[i] * market[i] if None not in (r[i], b[i], market[i]) else None
                    for i in range(len(days))]
    return out


def dest_analyse(data_dir, days, market, exit_z, th, explained, windows=(), info=None):
    """Inflows into post-quantum coins, relative to the crypto market."""
    idx = {d: i for i, d in enumerate(days)}
    rows, eps, table = [], [], {}
    raw_rel = {}  # sym -> (excess return, is_beta_adjusted per day), for window comparisons
    for sym, name, kind, _ in DEST:
        path = os.path.join(data_dir, f"dest_{sym.lower()}.csv")
        if not os.path.exists(path):
            rows.append(f"  {sym}: no data cached yet (run without --offline to download)")
            continue
        with open(path, newline="") as fh:
            data = {r["day"]: r for r in csv.DictReader(fh)}
        p = [num(data.get(d, {}).get("price")) for d in days]
        v = [log_pos(data.get(d, {}).get("volume")) for d in days]
        r = [None] + [math.log(p[i] / p[i - 1]) if p[i] and p[i - 1] else None for i in range(1, len(days))]
        # crude excess return (beta 1) for coins too new for a beta; replaced below when possible
        raw_rel[sym] = ([r[i] - market[i] if None not in (r[i], market[i]) else None
                         for i in range(len(days))], [False] * len(days))
        first = next((d for d, x in zip(days, p) if x is not None), None)
        if sum(x is not None for x in p) < MIN_PERIODS:
            rows.append(f"  {sym}: only {sum(x is not None for x in p)} days of data so far "
                        f"(from {first}); scoring starts after {MIN_PERIODS}")
            continue
        b = rolling_beta(r, market)
        rel = [r[i] - b[i] * market[i] if None not in (r[i], b[i], market[i]) else None for i in range(len(days))]
        z1 = robust_z(rel)
        z14 = robust_z(rolling_sum(rel), gap=GRADUAL_DAYS)
        zv = robust_z(v)
        zv14 = rolling_mean(zv)
        table[sym] = (z1, z14, zv, rel)
        crude, adj = raw_rel[sym]
        raw_rel[sym] = ([rel[i] if rel[i] is not None else crude[i] for i in range(len(days))],
                        [rel[i] is not None for i in range(len(days))])
        for i, d in enumerate(days):
            sharp = z1[i] is not None and z1[i] > Z_DEST and (zv[i] or 0) > Z_DEST_VOL
            slow = z14[i] is not None and z14[i] > Z_DEST and (zv14[i] or 0) > Z_DEST_VOL / 2
            if not (sharp or slow):
                continue
            # was a signature family being left around then? (the lower, "with support" bar)
            near = []
            for k, (e1, e14) in exit_z.items():
                if k not in FAMILIES:
                    continue
                win = range(max(0, i - GRADUAL_DAYS), min(len(days), i + 3))
                peak = max([-x for j in win for x in (e1[j], e14[j]) if x is not None], default=None)
                if peak is not None and peak >= th["gradual_sup"]:
                    near.append(f"{k} exit score {peak:.1f}")
            zz = z1[i] if sharp else z14[i]
            eps.append({"day": d, "sym": sym, "kind": "sharp" if sharp else f"{GRADUAL_DAYS}-day",
                        "z": zz, "near": near, "explained": explained.get(d, "")})
    # merge consecutive days per coin
    merged = []
    for e in sorted(eps, key=lambda x: (x["sym"], x["day"])):
        m = merged[-1] if merged else None
        if m and m["sym"] == e["sym"] and (date.fromisoformat(e["day"]) - date.fromisoformat(m["end"])).days <= 3:
            m["end"] = e["day"]
            m["z"] = max(m["z"], e["z"])
            m["near"] = sorted(set(m["near"]) | set(e["near"]))
            m["explained"] = m["explained"] or e["explained"]
        else:
            merged.append({**e, "start": e["day"], "end": e["day"]})
    merged.sort(key=lambda m: m["end"], reverse=True)

    if table:
        with open(os.path.join(os.path.dirname(os.path.abspath(data_dir)), "cm_dest_scores.csv"), "w",
                  newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["day"] + [f"{s}_{k}" for s in table for k in
                                  ("excess_return_pct", "inflow_1d", f"inflow_{GRADUAL_DAYS}d", "volume_z")])
            for i, d in enumerate(days):
                row = [d]
                for t in table.values():
                    row += ["" if t[3][i] is None else f"{100 * (math.exp(t[3][i]) - 1):.1f}"]
                    row += ["" if x[i] is None else f"{x[i]:.2f}" for x in t[:3]]
                w.writerow(row)

    L = ["", "Destination watch: coins with no elliptic curves",
         "  (positive = buying beyond what the crypto market explains; "
         f"{Z_DEST:.0f}+ with volume up is flagged)"]
    kinds = {s: k for s, _, k, _ in DEST}

    def pct(x):
        return f"{100 * (math.exp(x) - 1):+.1f}%"

    def co_moves(start, end):
        """Each destination coin's total move beyond the market from start to end."""
        js = [idx[d] for d in days if start <= d <= end]
        out = []
        for s, (rr, adj) in raw_rel.items():
            xs = [rr[j] for j in js if rr[j] is not None]
            if not xs:
                out.append(f"{s} no data")
                continue
            star = "" if all(adj[j] for j in js if rr[j] is not None) else "*"
            gaps = f" ({len(xs)}/{len(js)} days)" if len(xs) < len(js) else ""
            out.append(f"{s} {pct(sum(xs))}{star}{gaps}")
        return out
    if table:
        L.append(f"  {'day':10}  " + "  ".join(f"{s + ' 1d/14d/vol':>17}" for s in table))
        for d in days[-7:]:
            i = idx[d]
            cells = [f"{fmt(t[0][i]).strip():>5}/{fmt(t[1][i]).strip():>5}/{fmt(t[2][i]).strip():>5}"
                     for t in table.values()]
            L.append(f"  {d}  " + "  ".join(f"{c:>17}" for c in cells))
    L += rows
    # Never hide destination episodes: buying that starts BEFORE a public
    # warning is exactly what we are looking for. Show the nearby event and
    # whether the inflow led or followed it.
    L.append(f"  Inflow episodes: {len(merged)} (all shown; events are labelled, not hidden)")
    for m in merged[:20]:
        span = m["start"] if m["start"] == m["end"] else f"{m['start']} to {m['end']}"
        L.append(f"    {span}: {m['kind']} inflow into {m['sym']} ({kinds[m['sym']]}), peak {m['z']:.1f}")
        if m["near"]:
            L.append("        coincides with: " + "; ".join(m["near"]))
        if m["explained"]:
            label, _, ev = m["explained"].rpartition(" [")
            lead = (date.fromisoformat(ev.rstrip("]")) - date.fromisoformat(m["start"])).days
            when = (f"STARTED {lead} DAYS BEFORE it" if lead > 0 else
                    "started the same day" if lead == 0 else f"started {-lead} days after it")
            L.append(f"        near event: {label} ({ev.rstrip(']')}); {when}")
        if not m["near"] and not m["explained"]:
            L.append("        no family exit and no listed event: check the coin's own news")
        if len(raw_rel) > 1:
            # sector-wide or one coin? (a single buyer or coin news moves one coin only)
            L.append("        all destination coins over this span: " + "; ".join(co_moves(m["start"], m["end"])))

    # Requested windows (--dest-window): day-by-day comparison of all destination coins
    for start, end in windows:
        js = [idx[d] for d in days if start <= d <= end]
        if not js:
            L += ["", f"  Window {start} to {end}: no days in the data"]
            continue
        syms = list(raw_rel)
        L += ["", f"  Window {start} to {end}: move beyond the market, by day "
                  "(1-day inflow score in brackets where the coin has enough history)"]
        L.append(f"  {'day':10}  " + "  ".join(f"{s:>15}" for s in syms))
        for j in js:
            cells = []
            for s in syms:
                rr, adj = raw_rel[s]
                if rr[j] is None:
                    cells.append(f"{'-':>15}")
                    continue
                z = table[s][0][j] if s in table else None
                c = pct(rr[j]) + ("" if adj[j] else "*") + (f" ({z:.1f})" if z is not None else "")
                cells.append(f"{c:>15}")
            L.append(f"  {days[j]}  " + "  ".join(cells))
        L.append(f"  {'total':10}  " + "  ".join(f"{c.split(' ', 1)[1]:>15}" for c in co_moves(start, end)))
    if raw_rel and (windows or merged):
        L.append("  * = crude excess return (coin minus market median, beta 1): too little history for a beta.")
    L.append("  Daily scores: cm_dest_scores.csv (excess_return_pct = move beyond the market that day).")
    L.append("  Note: free CoinGecko history covers the last 365 days; the cache grows from there.")
    if info is not None:
        info["episodes"] = merged
    return L


# ------------------------------------------------------------------ statistics

def robust_z(xs, window=WINDOW, minp=MIN_PERIODS, gap=0):
    """z-score of each value against the median/MAD of earlier values only.
    `gap` skips the most recent days, so a 7-day sum is not compared with
    baseline days that overlap it."""
    out = [None] * len(xs)
    for i, x in enumerate(xs):
        if x is None:
            continue
        past = [v for v in xs[max(0, i - gap - window):max(0, i - gap)] if v is not None]
        if len(past) < minp:
            continue
        med = statistics.median(past)
        mad = statistics.median([abs(v - med) for v in past])
        if mad > 0:
            out[i] = (x - med) / (1.4826 * mad)
    return out


def rolling_sum(xs, k=GRADUAL_DAYS, need=10):
    out = []
    for i in range(len(xs)):
        w = [v for v in xs[max(0, i - k + 1):i + 1] if v is not None]
        out.append(sum(w) * k / len(w) if len(w) >= need else None)
    return out


def rolling_mean(xs, k=GRADUAL_DAYS, need=8):
    out = []
    for i in range(len(xs)):
        w = [v for v in xs[max(0, i - k + 1):i + 1] if v is not None]
        out.append(sum(w) / len(w) if len(w) >= need else None)
    return out


def rolling_beta(y, x, window=WINDOW, minp=MIN_PERIODS):
    """Beta of y on x over the previous `window` days (past only), clipped to 0..3."""
    out = [None] * len(y)
    for i in range(len(y)):
        pts = [(a, b) for a, b in zip(y[max(0, i - window):i], x[max(0, i - window):i])
               if a is not None and b is not None]
        if len(pts) < minp:
            continue
        mx = sum(b for _, b in pts) / len(pts)
        my = sum(a for a, _ in pts) / len(pts)
        var = sum((b - mx) ** 2 for _, b in pts)
        if var > 0:
            out[i] = max(0.0, min(3.0, sum((a - my) * (b - mx) for a, b in pts) / var))
    return out


def mean(xs):
    xs = [v for v in xs if v is not None]
    return sum(xs) / len(xs) if xs else None


def med(xs):
    xs = [v for v in xs if v is not None]
    return statistics.median(xs) if xs else None


def num(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def log_pos(v):
    x = num(v)
    return math.log(x) if x is not None and x > 0 else None


def fmt(z):
    return f"{z:6.1f}" if z is not None else f"{'-':>6}"


# ------------------------------------------------------------------ analysis

def analyse(data_dir, events_csv=None, out_prefix="cm", calibrate=False,
            calib_end="2026-05-15", target=1.0, dest_windows=(), full=False, save_state=True):
    raw = {a: load_cache(data_dir, a) for a in ASSETS}
    raw = {a: d for a, d in raw.items() if d}
    if not raw:
        sys.exit("No cached data. Run without --offline first.")
    days = sorted(set().union(*[d.keys() for d in raw.values()]))
    n = len(days)

    def series(asset, metric, f=num):
        d = raw.get(asset, {})
        return [f(d.get(day, {}).get(metric)) for day in days]

    # daily log returns
    ret = {}
    for a in raw:
        p = series(a, "PriceUSD")
        ret[a] = [None] + [math.log(p[i] / p[i - 1]) if p[i] and p[i - 1] else None for i in range(1, n)]

    # Remove each coin's normal sensitivity to the whole market (its beta,
    # from the previous 180 days). Smaller, riskier coins rise and fall more
    # than large ones in every rally or crash; without this, ordinary market
    # swings look like one family being abandoned.
    market = []
    for i in range(n):
        rs = [ret[a][i] for a in ret if ret[a][i] is not None]
        market.append(statistics.median(rs) if len(rs) >= 5 else None)
    res = {}
    for a, r in ret.items():
        b = rolling_beta(r, market)
        res[a] = [r[i] - b[i] * market[i] if None not in (r[i], b[i], market[i]) else None for i in range(n)]
    raw_ret = ret  # unadjusted, for counting how many coins fell
    ret = res  # from here on, "returns" are market-adjusted

    fams = {f: [m for m in ms if m in raw] for f, ms in FAMILIES.items()}
    # median, not mean: one coin's surge (or collapse) must not move the family
    fam_ret = {f: [med([ret[m][i] for m in ms]) if sum(ret[m][i] is not None for m in ms) >= MIN_MEMBERS
                   else None for i in range(n)] for f, ms in fams.items()}

    def others(f, i):
        return mean([fam_ret[g][i] for g in fams if g != f])

    # z-scores for supporting signals
    z_vol = {a: robust_z(series(a, "volume_reported_spot_usd_1d", log_pos)) for a in raw}
    z_act = {}
    for a in raw:
        za = robust_z(series(a, "AdrActCnt", log_pos))
        zt = robust_z(series(a, "TxTfrCnt", log_pos))
        z_act[a] = [max([v for v in (x, y) if v is not None], default=None) for x, y in zip(za, zt)]
    flows = {}
    for a in ("btc", "eth"):
        if a not in raw:
            continue
        fin, fout, sply = series(a, "FlowInExNtv"), series(a, "FlowOutExNtv"), series(a, "SplyExNtv")
        dep = [math.log(x) if x and x > 0 else None for x in fin]
        wd = [(o - f) / s if None not in (o, f, s) and s > 0 else None
              for o, f, s in zip(fout, fin, [None] + sply[:-1])]
        flows[a] = {"dep1": robust_z(dep), "wd1": robust_z(wd),
                    "dep7": robust_z(rolling_mean(dep), gap=GRADUAL_DAYS, minp=MIN_PERIODS_GRADUAL),
                    "wd7": robust_z(rolling_sum(wd), gap=GRADUAL_DAYS, minp=MIN_PERIODS_GRADUAL)}
    custody_of = {"secp256k1": "btc", "eth": "eth"}  # which exchange-flow series speak for whom

    def evidence(f, members, i, gradual):
        """Supporting and contrary evidence around day i for family/coin f."""
        sup, con = [], []
        rng_ = range(max(0, i - GRADUAL_DAYS + 1), i + 1) if gradual else [i]
        v = med([mean([z_vol[m][j] for j in rng_]) for m in members if m in z_vol])
        if v is not None and v > (1.0 if gradual else 2.0):
            sup.append(f"trading volume up (median z {v:.1f})")
        acts = [mean([z_act[m][j] for j in rng_]) for m in members if m in z_act]
        acts = [x for x in acts if x is not None]
        if len(acts) >= min(MIN_MEMBERS, len(members)) and acts:
            hi = sum(1 for x in acts if x > (1.5 if gradual else 3.0))
            if hi / len(acts) >= 0.5:
                sup.append(f"on-chain activity up on {hi}/{len(acts)} chains")
        c = custody_of.get(f)
        if c in flows:
            dz = flows[c]["dep7" if gradual else "dep1"][i]
            wz = flows[c]["wd7" if gradual else "wd1"][i]
            name = {"btc": "Bitcoin", "eth": "Ethereum"}[c]
            if dz is not None and dz > Z_FLOW:
                sup.append(f"{name} deposits to exchanges up (z {dz:.1f})")
            if wz is not None and wz > Z_FLOW:
                con.append(f"{name} withdrawals to self-custody up too (z {wz:.1f}): looks more like type 1")
        return sup, con

    # ---- precompute everything the detector needs (thresholds come later)
    exit_z, fam_members = {}, {}
    for f, ms in fams.items():
        spread = [fam_ret[f][i] - others(f, i) if fam_ret[f][i] is not None and others(f, i) is not None
                  else None for i in range(n)]
        z1 = robust_z(spread)
        z7 = robust_z(rolling_sum(spread), gap=GRADUAL_DAYS, minp=MIN_PERIODS_GRADUAL)
        exit_z[f] = (z1, z7)
        mem_rel = {m: [ret[m][i] - others(f, i) if ret[m][i] is not None and others(f, i) is not None
                       else None for i in range(n)] for m in ms}
        fam_members[f] = ({m: robust_z(r) for m, r in mem_rel.items()},
                          {m: rolling_sum(r) for m, r in mem_rel.items()})
    for a in WATCH:
        if a not in raw:
            continue
        rel = [ret[a][i] - mean([fam_ret[f][i] for f in fams]) if ret[a][i] is not None and
               mean([fam_ret[f][i] for f in fams]) is not None else None for i in range(n)]
        exit_z[a] = (robust_z(rel), robust_z(rolling_sum(rel), gap=GRADUAL_DAYS, minp=MIN_PERIODS_GRADUAL))

    ev_cache = {}

    def evidence_cached(who, members, i, gradual):
        key = (who, i, gradual)
        if key not in ev_cache:
            ev_cache[key] = evidence(who, members, i, gradual)
        return ev_cache[key]

    def detect(th):
        """Flags for a given set of thresholds."""
        flags = []

        def add_flag(i, who, kind, z, breadth_txt, members, watched=False):
            sup, con = evidence_cached(who, members, i, kind == "gradual")
            if kind == "gradual" and -z < th["gradual"] and not sup:
                return  # the lower gradual level only counts with supporting evidence
            if watched and not sup:
                return  # single coins move on their own news: need supporting evidence
            strength = "weak" if con or not sup else ("strong" if len(sup) >= 2 else "moderate")
            flags.append({"day": days[i], "who": who, "kind": kind, "z": z, "breadth": breadth_txt,
                          "strength": strength, "support": "; ".join(sup), "against": "; ".join(con)})

        for f, ms in fams.items():
            z1, z7 = exit_z[f]
            mem_z1, mem_7 = fam_members[f]
            for i in range(n):
                if z1[i] is not None and z1[i] < -th["sharp"]:
                    zs = [mem_z1[m][i] for m in ms if mem_z1[m][i] is not None]
                    lag = sum(1 for z in zs if z < -2)
                    if len(zs) >= MIN_MEMBERS and lag / len(zs) >= BREADTH:
                        add_flag(i, f, "sharp", z1[i], f"{lag}/{len(zs)} coins lagging", ms)
                if z7[i] is not None and z7[i] < -th["gradual_sup"]:
                    rs = [mem_7[m][i] for m in ms if mem_7[m][i] is not None]
                    lag = sum(1 for r in rs if r < 0)
                    if len(rs) >= MIN_MEMBERS and lag / len(rs) >= BREADTH:
                        add_flag(i, f, "gradual", z7[i],
                                 f"{lag}/{len(rs)} coins lagging over {GRADUAL_DAYS} days", ms)
        for a in WATCH:
            if a not in exit_z:
                continue
            z1, z7 = exit_z[a]
            for i in range(n):
                if z1[i] is not None and z1[i] < -th["watch"]:
                    add_flag(i, a, "sharp", z1[i], "", [a], watched=True)
                elif z7[i] is not None and z7[i] < -th["watch_14"]:
                    add_flag(i, a, "gradual", z7[i], "", [a], watched=True)
        return flags

    # ---- known events (each explains episodes only for the coins in its scope)
    targets = list(FAMILIES) + list(WATCH) + ["btc", "ec", "dest"]
    groups = {"all": targets, "families": list(FAMILIES) + list(WATCH) + ["btc", "ec"]}
    explained = {t: {} for t in targets}
    _dist = {t: {} for t in targets}
    if events_csv:
        with open(events_csv, newline="") as fh:
            for r in csv.DictReader(fh):
                d0 = date.fromisoformat(r["date"].strip())
                scope = set()
                for tok in (r.get("scope") or "all").split(";"):
                    tok = tok.strip()
                    if not tok:
                        continue
                    if tok in groups:
                        scope.update(groups[tok])
                    elif tok in targets:
                        scope.add(tok)
                    else:
                        sys.exit(f"events.csv: unknown scope '{tok}' on {d0} "
                                 f"(use {', '.join(targets + list(groups))})")
                for t in scope or targets:
                    for k in range(-2, 8 + GRADUAL_DAYS):
                        day = (d0 + timedelta(days=k)).isoformat()
                        if day not in _dist[t] or abs(k) < _dist[t][day]:  # nearest event wins
                            _dist[t][day] = abs(k)
                            explained[t][day] = f"{r['label']} [{d0.isoformat()}]"

    def merge(flags):
        """Merge consecutive flagged days for the same family/coin into episodes."""
        flags = sorted(flags, key=lambda x: (x["who"], x["day"]))
        episodes = []
        rank = {"weak": 0, "moderate": 1, "strong": 2}
        for fl in flags:
            e = episodes[-1] if episodes else None
            if e and e["who"] == fl["who"] and \
                    (date.fromisoformat(fl["day"]) - date.fromisoformat(e["end"])).days <= 3:
                if fl["day"] != e["end"]:
                    e["days"] += 1
                e["end"] = fl["day"]
                e["kinds"].add(fl["kind"])
                if fl["z"] < e["peak_z"]:
                    e.update(peak_z=fl["z"], peak_day=fl["day"], breadth=fl["breadth"])
                if rank[fl["strength"]] > rank[e["strength"]]:
                    e.update(strength=fl["strength"], support=fl["support"], against=fl["against"])
                e["explained_by"] = e["explained_by"] or explained[fl["who"]].get(fl["day"], "")
            else:
                episodes.append({**fl, "kinds": {fl["kind"]}, "start": fl["day"], "end": fl["day"],
                                 "days": 1, "peak_z": fl["z"], "peak_day": fl["day"],
                                 "explained_by": explained[fl["who"]].get(fl["day"], "")})
        for e in episodes:
            e["kind"] = " and ".join(k for k in ("sharp", "gradual") if k in e["kinds"])
        return episodes

    # ---- thresholds: calibrate, load a saved calibration, or use defaults
    base = {"sharp": Z_SHARP, "gradual": Z_GRADUAL, "gradual_sup": Z_GRADUAL_SUPPORTED}
    single = {"watch": Z_WATCH, "watch_14": Z_WATCH_14}  # fixed: not scaled by calibration

    def false_alarms(th, end):
        """Baseline episodes: (families only, including the single watched coins)."""
        eps = [e for e in merge(detect(th)) if first_scored <= e["start"] <= end]
        return sum(1 for e in eps if e["who"] in FAMILIES), len(eps)
    calib_file = os.path.join(data_dir, "..", f"{out_prefix}_calibration.json")
    calib_file = os.path.normpath(calib_file)
    first_scored = next((days[i] for i in range(n) if any(exit_z[k][1][i] is not None for k in exit_z)), days[-1])
    th, calib_note = {**base, **single}, "default thresholds (not calibrated; run with --calibrate)"
    if calibrate:
        if calib_end <= first_scored:
            sys.exit(f"Calibration needs data before {calib_end}; scored data starts {first_scored}.")
        years = (date.fromisoformat(calib_end) - date.fromisoformat(first_scored)).days / 365.25
        print(f"Calibrating on {first_scored} to {calib_end} ({years:.1f} years), "
              f"target {target} false family episodes per year ...")
        chosen = None
        for step in range(0, 61):
            k = 1.0 + 0.05 * step
            trial = {key: v * k for key, v in base.items()}
            count, _ = false_alarms({**trial, **single}, calib_end)
            rate = count / years
            if rate <= target:
                chosen = (k, trial, rate, count)
                break
        if chosen is None:
            k = 4.0
            trial = {key: v * k for key, v in base.items()}
            count, _ = false_alarms({**trial, **single}, calib_end)
            chosen = (k, trial, count / years, count)
            print("  could not reach the target; using the strictest setting tried")
        k, th, rate, count = chosen
        saved = {"scale": round(k, 2), "thresholds": {key: round(v, 2) for key, v in th.items()},
                 "baseline_start": first_scored, "baseline_end": calib_end,
                 "baseline_episodes": count, "baseline_rate_per_year": round(rate, 2),
                 "target_per_year": target, "calibrated_on": max(days)}
        with open(calib_file, "w") as fh:
            json.dump(saved, fh, indent=2)
        print(f"  thresholds x{k:.2f}: {count} family episodes in the baseline ({rate:.2f}/year). "
              f"Saved to {calib_file}\n")
    if os.path.exists(calib_file):
        with open(calib_file) as fh:
            saved = json.load(fh)
        # take only the family thresholds: older files also hold a scaled "watch", no longer used
        th = {**{key: float(saved["thresholds"][key]) for key in base}, **single}
        n_fam, n_all = false_alarms(th, saved["baseline_end"])
        yrs = (date.fromisoformat(saved["baseline_end"]) - date.fromisoformat(first_scored)).days / 365.25
        calib_note = (f"calibrated on {saved['baseline_start']} to {saved['baseline_end']}: family thresholds "
                      f"x{saved['scale']}, {n_fam / yrs:.2f} false family episodes/year there "
                      f"({n_all / yrs:.2f} with ETH and XRP)")

    episodes = merge(detect(th))
    episodes.sort(key=lambda e: e["end"], reverse=True)

    # ---- all elliptic curves at once (separate from the family test and its calibration)
    ec_z1 = robust_z(market)
    ec_z14 = robust_z(rolling_sum(market), gap=GRADUAL_DAYS, minp=MIN_PERIODS_GRADUAL)
    nonec = dest_relative(data_dir, days, market)
    basket = [med([r[i] for r in nonec.values()]) for i in range(n)]
    nz1 = robust_z(basket)
    nz14 = robust_z(rolling_sum(basket), gap=GRADUAL_DAYS)
    ec_flags = []
    for i in range(n):
        for kind, ez, nz, thr in (("sharp", ec_z1, nz1, Z_EC_DROP), ("gradual", ec_z14, nz14, Z_EC_DROP_14)):
            if ez[i] is None or ez[i] > -thr:
                continue
            gradual = kind == "gradual"
            have = [a for a in raw_ret if raw_ret[a][i] is not None]
            down = sum(1 for a in have if raw_ret[a][i] < 0)
            sup, con = [], []
            if nz[i] is not None:
                ups = sum(1 for r in nonec.values() if r[i] is not None and r[i] > 0)
                cnt = sum(1 for r in nonec.values() if r[i] is not None)
                if nz[i] >= Z_NONEC:
                    sup.append(f"coins with no elliptic curves held up or rose (z {nz[i]:.1f}, {ups}/{cnt} up)")
                elif nz[i] <= -Z_NONEC:
                    con.append(f"coins with no elliptic curves fell too (z {nz[i]:.1f}): looks like an ordinary sell-off")
            rng_ = range(max(0, i - GRADUAL_DAYS + 1), i + 1) if gradual else [i]
            v = med([mean([z_vol[a][j] for j in rng_]) for a in z_vol])
            if v is not None and v > (1.0 if gradual else 2.0):
                sup.append(f"trading volume up (median z {v:.1f})")
            for c, name in (("btc", "Bitcoin"), ("eth", "Ethereum")):
                if c in flows:
                    dz = flows[c]["dep7" if gradual else "dep1"][i]
                    if dz is not None and dz > Z_FLOW:
                        sup.append(f"{name} deposits to exchanges up (z {dz:.1f})")
            div = any(x.startswith("coins with no elliptic") for x in sup)
            strength = ("weak" if con else "strong" if div and len(sup) >= 2
                        else "moderate" if div or len(sup) >= 2 else "weak")
            ec_flags.append({"day": days[i], "who": "ec", "kind": kind, "z": ez[i],
                             "breadth": f"{down}/{len(have)} coins down"
                                        + ("" if nz[i] is not None else "; no data yet on coins without elliptic curves"),
                             "strength": strength,
                             "support": "; ".join(sup), "against": "; ".join(con)})
            break  # one flag per day; sharp takes precedence
    ec_episodes = merge(ec_flags)
    ec_episodes.sort(key=lambda e: e["end"], reverse=True)

    # ---- Bitcoin against Ethereum: same curve, so a gap is a worry about Bitcoin itself
    btc_episodes, b1, b14 = [], [None] * n, [None] * n
    b_rel = b_btc = b_eth = [None] * n
    if "btc" in ret and "eth" in ret:
        b_rel = [ret["btc"][i] - ret["eth"][i] if None not in (ret["btc"][i], ret["eth"][i]) else None
                 for i in range(n)]
        b_btc, b_eth = ret["btc"], ret["eth"]
        rel14, btc14, eth14 = rolling_sum(b_rel), rolling_sum(b_btc), rolling_sum(b_eth)
        b1 = robust_z(b_rel)
        b14 = robust_z(rel14, gap=GRADUAL_DAYS, minp=MIN_PERIODS_GRADUAL)
        bflags = []
        for i in range(n):
            for kind, z, r, b, e in (("sharp", b1[i], b_rel[i], b_btc[i], b_eth[i]),
                                     ("gradual", b14[i], rel14[i], btc14[i], eth14[i])):
                if z is None or z > -Z_BTC or None in (r, b, e):
                    continue
                if not (b < 0 and b <= 0.5 * r):
                    continue  # Ethereum rallying on its own news, not Bitcoin falling
                gradual = kind == "gradual"
                rng_ = range(max(0, i - GRADUAL_DAYS + 1), i + 1) if gradual else [i]
                sup, con = [], []
                v = mean([z_vol["btc"][j] for j in rng_]) if "btc" in z_vol else None
                if v is not None and v > (1.0 if gradual else 2.0):
                    sup.append(f"Bitcoin trading volume up (z {v:.1f})")
                if "btc" in flows:
                    dz = flows["btc"]["dep7" if gradual else "dep1"][i]
                    wz = flows["btc"]["wd7" if gradual else "wd1"][i]
                    if dz is not None and dz > Z_FLOW:
                        sup.append(f"Bitcoin deposits to exchanges up (z {dz:.1f})")
                    if wz is not None and wz > Z_FLOW:
                        con.append(f"Bitcoin withdrawals to self-custody up too (z {wz:.1f}): looks more like type 1")
                strength = "weak" if con or not sup else ("strong" if len(sup) >= 2 else "moderate")
                pct = lambda x: f"{100 * (math.exp(x) - 1):+.1f}%"
                bflags.append({"day": days[i], "who": "btc", "kind": kind, "z": z,
                               "breadth": f"Bitcoin {pct(b)}, Ethereum {pct(e)} beyond the market"
                                          + (f" over {GRADUAL_DAYS} days" if gradual else ""),
                               "strength": strength, "support": "; ".join(sup), "against": "; ".join(con)})
                break  # one flag per day; sharp takes precedence
        btc_episodes = merge(bflags)
        btc_episodes.sort(key=lambda e: e["end"], reverse=True)

    # ---- CSV outputs
    with open(f"{out_prefix}_episodes.csv", "w", newline="") as fh:
        cols = ["start", "end", "days", "who", "kind", "peak_day", "peak_z", "breadth", "strength",
                "support", "against", "explained_by"]
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for e in episodes + ec_episodes + btc_episodes:
            w.writerow({**e, "peak_z": f"{e['peak_z']:.2f}"})
    with open(f"{out_prefix}_scores.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        hdr = ["day"] + [f"{k}_exit_{t}" for k in exit_z for t in ("1d", f"{GRADUAL_DAYS}d")] + \
              [f"{a}_{k}" for a in flows for k in ("dep1", "wd1", "dep7", "wd7")] + \
              ["ec_market_pct", "ec_drop_1d", f"ec_drop_{GRADUAL_DAYS}d", "nonec_1d", f"nonec_{GRADUAL_DAYS}d",
               "btc_vs_eth_1d", f"btc_vs_eth_{GRADUAL_DAYS}d"]
        w.writerow(hdr)
        for i, d in enumerate(days):
            row = [d]
            for k in exit_z:
                row += ["" if z[i] is None else f"{-z[i]:.2f}" for z in exit_z[k]]
            for a in flows:
                row += ["" if flows[a][k][i] is None else f"{flows[a][k][i]:.2f}"
                        for k in ("dep1", "wd1", "dep7", "wd7")]
            row += ["" if market[i] is None else f"{100 * (math.exp(market[i]) - 1):.1f}"]
            row += ["" if z[i] is None else f"{-z[i]:.2f}" for z in (ec_z1, ec_z14)]
            row += ["" if z[i] is None else f"{z[i]:.2f}" for z in (nz1, nz14)]
            row += ["" if z[i] is None else f"{-z[i]:.2f}" for z in (b1, b14)]
            w.writerow(row)

    # ---- report
    L = ["Type 2 exit monitor (Coin Metrics Community data)", "=" * 50, ""]
    latest = {a: max(d) for a, d in raw.items()}
    newest = max(latest.values())
    stale = [a for a, d in latest.items() if (date.fromisoformat(newest) - date.fromisoformat(d)).days > 3]
    L.append(f"Data to {newest}." + (f" Stale (>3 days behind): {', '.join(stale)}" if stale else ""))
    missing = [a for a in ASSETS if a not in raw]
    if missing:
        L.append(f"No data for: {', '.join(missing)}")
    L.append(f"Thresholds: {calib_note}.")
    if newest >= FLOW_CAUTION[0]:
        L.append(f"Caution: exchange flows unreliable since {FLOW_CAUTION[0]}: {FLOW_CAUTION[1]}.")
    L += ["", "Exit scores, last 7 days. Positive = money leaving that group relative to the others;",
          f"families: one-day {th['sharp']:.1f}+ or {GRADUAL_DAYS}-day {th['gradual']:.1f}+ is abnormal "
          f"({th['gradual_sup']:.1f}+ with supporting signals). Family scores mirror each other.",
          f"ETH and XRP: one-day {th['watch']:.1f}+ or {GRADUAL_DAYS}-day {th['watch_14']:.1f}+, "
          "only with supporting signals.", ""]
    keys = list(exit_z)
    L.append(f"  {'day':10}  " + "  ".join(f"{k[:9]:>9} 1d/{GRADUAL_DAYS}d" for k in keys) + f"  BTC dep/wd {GRADUAL_DAYS}d")
    for i in range(max(0, n - 7), n):
        cells = []
        for k in keys:
            z1, z7 = exit_z[k]
            cells.append(f"{fmt(-z1[i] if z1[i] is not None else None)}/{fmt(-z7[i] if z7[i] is not None else None).strip():>5}")
        b = flows.get("btc")
        bt = f"{fmt(b['dep7'][i])}/{fmt(b['wd7'][i]).strip():>5}" if b else ""
        L.append(f"  {days[i]}  " + "  ".join(f"{c:>15}" for c in cells) + f"  {bt}")

    live = [e for e in episodes if not e["explained_by"]]
    recent_cut = (date.fromisoformat(newest) - timedelta(days=30)).isoformat()
    ongoing = [e for e in live if e["end"] >= recent_cut]
    L += ["", f"Episodes in the last 30 days: {len(ongoing)}"]
    names = {**{f: f"{f} family" for f in FAMILIES}, **WATCH, "ec": "all elliptic-curve coins at once",
             "btc": "Bitcoin (relative to Ethereum)"}

    def describe(e):
        span = e["start"] if e["start"] == e["end"] else f"{e['start']} to {e['end']}"
        out = [f"  [{e['strength'].upper()}] {span}: {e['kind']} exit from {names[e['who']]}, "
               f"peak {-e['peak_z']:.1f} on {e['peak_day']}" + (f", {e['breadth']}" if e["breadth"] else "")]
        if e["support"]:
            out.append(f"      supporting: {e['support']}")
        if e["against"]:
            out.append(f"      against:    {e['against']}")
        if not e["support"] and not e["against"]:
            out.append("      no supporting signals: price only")
        return out

    for e in ongoing:
        L += describe(e)
    older = [e for e in live if e["end"] < recent_cut]
    L += ["", f"Earlier unexplained episodes: {len(older)} (newest first, up to 25)"]
    for e in older[:25]:
        L += describe(e)
    n_exp = len(episodes) - len(live)
    if n_exp:
        L.append(f"\n{n_exp} episodes overlap events.csv and are omitted (see cm_episodes.csv).")

    # watch level: exit scores below the episode thresholds, not part of any episode
    in_ep = set()
    for e in episodes:
        d = date.fromisoformat(e["start"])
        while d <= date.fromisoformat(e["end"]):
            in_ep.add((e["who"], d.isoformat()))
            d += timedelta(days=1)
    def watch_hits(i):
        out = []
        for k in exit_z:
            s1, s14 = [(-z[i] if z[i] is not None else None) for z in exit_z[k]]
            if max([x for x in (s1, s14) if x is not None], default=0) >= WATCH_LEVEL and (k, days[i]) not in in_ep:
                out.append((k, s1, s14))
        return out
    b_end = saved["baseline_end"] if os.path.exists(calib_file) else calib_end
    runs, last = 0, None
    for i in range(n):
        if first_scored <= days[i] < b_end and watch_hits(i):
            if last is None or i - last > 3:
                runs += 1
            last = i
    b_years = max((date.fromisoformat(b_end) - date.fromisoformat(first_scored)).days / 365.25, 0.1)
    L += ["", f"Watch level: exit scores of {WATCH_LEVEL:.1f}+ not part of an episode, last 30 days",
          f"  (in the baseline such days came about {runs / b_years:.1f} times a year, often in ordinary crashes)"]
    shown = 0
    for i in range(n):
        if days[i] < recent_cut:
            continue
        for k, s1, s14 in watch_hits(i):
            mk = "" if market[i] is None else f"; elliptic-curve market {100 * (math.exp(market[i]) - 1):+.1f}% that day"
            ex = explained[k].get(days[i], "")
            L.append(f"  {days[i]}  {k}: 1d {fmt(s1).strip()}, {GRADUAL_DAYS}d {fmt(s14).strip()}{mk}"
                     + (f"; near event: {ex}" if ex else ""))
            shown += 1
    if not shown:
        L.append("  none")

    L += ["", "All elliptic curves at once: the elliptic-curve market against coins with none",
          f"  (EC drop = fall of the median elliptic-curve coin, robust z; one-day {Z_EC_DROP:.0f}+ or "
          f"{GRADUAL_DAYS}-day {Z_EC_DROP_14:.0f}+ is surfaced.",
          "   Non-EC = median move of the coins with no elliptic curves beyond what the market explains;",
          f"   {Z_NONEC:.0f}+ means they held up, which is what a cryptographic cause would predict.)",
          f"  {'day':10}  {'EC market':>9}  {'EC drop 1d/' + str(GRADUAL_DAYS) + 'd':>15}  "
          f"{'non-EC 1d/' + str(GRADUAL_DAYS) + 'd':>15}"]
    for i in range(max(0, n - 7), n):
        mk = "-" if market[i] is None else f"{100 * (math.exp(market[i]) - 1):+.1f}%"
        dr = f"{fmt(-ec_z1[i] if ec_z1[i] is not None else None)}/{fmt(-ec_z14[i] if ec_z14[i] is not None else None).strip():>5}"
        ne = f"{fmt(nz1[i])}/{fmt(nz14[i]).strip():>5}"
        L.append(f"  {days[i]}  {mk:>9}  {dr:>15}  {ne:>15}")
    ec_live = [e for e in ec_episodes if not e["explained_by"]]
    ec_recent = [e for e in ec_live if e["end"] >= recent_cut]
    ec_older = [e for e in ec_live if e["end"] < recent_cut]
    L.append(f"  Episodes in the last 30 days: {len(ec_recent)}")
    for e in ec_recent:
        L += ["  " + x for x in describe(e)]
    L.append(f"  Earlier unexplained: {len(ec_older)} (newest first, up to 10)")
    for e in ec_older[:10]:
        L += ["  " + x for x in describe(e)]
    if len(ec_episodes) > len(ec_live):
        L.append(f"  {len(ec_episodes) - len(ec_live)} more overlap events.csv (see cm_episodes.csv, who = ec).")
    L += ["", "Bitcoin against Ethereum (both secp256k1): a worry about Bitcoin itself, not the curve",
          f"  (positive = Bitcoin falling behind Ethereum beyond what the market explains, robust z; one-day or",
          f"   {GRADUAL_DAYS}-day {Z_BTC:.0f}+ is surfaced when Bitcoin itself fell and accounts for at least half the gap)",
          f"  {'day':10}  {'BTC-ETH 1d/' + str(GRADUAL_DAYS) + 'd':>15}  {'BTC beyond mkt':>14}  {'ETH beyond mkt':>14}"]
    pc = lambda x: "-" if x is None else f"{100 * (math.exp(x) - 1):+.1f}%"
    for i in range(max(0, n - 7), n):
        sc = f"{fmt(-b1[i] if b1[i] is not None else None)}/{fmt(-b14[i] if b14[i] is not None else None).strip():>5}"
        L.append(f"  {days[i]}  {sc:>15}  {pc(b_btc[i]):>14}  {pc(b_eth[i]):>14}")
    b_live = [e for e in btc_episodes if not e["explained_by"]]
    b_recent = [e for e in b_live if e["end"] >= recent_cut]
    b_older = [e for e in b_live if e["end"] < recent_cut]
    L.append(f"  Episodes in the last 30 days: {len(b_recent)}")
    for e in b_recent:
        L += ["  " + x for x in describe(e)]
    L.append(f"  Earlier unexplained: {len(b_older)} (newest first, up to 10)")
    for e in b_older[:10]:
        L += ["  " + x for x in describe(e)]
    if len(btc_episodes) > len(b_live):
        L.append(f"  {len(btc_episodes) - len(b_live)} more overlap events.csv (see cm_episodes.csv, who = btc).")
    dinfo = {}
    L += dest_analyse(data_dir, days, market, exit_z, th, explained["dest"], dest_windows, info=dinfo)
    L += ["", "STRONG = price exit plus two supporting signals and nothing against.",
          f"Files: {out_prefix}_report.txt (brief), {out_prefix}_report_full.txt, {out_prefix}_episodes.csv, "
          f"{out_prefix}_scores.csv" + (f", {out_prefix}_chart.png" if _chart(days, exit_z, out_prefix, th) else "")]
    report = "\n".join(L)
    with open(f"{out_prefix}_report_full.txt", "w") as fh:
        fh.write(report + "\n")

    # ---- brief: what changed since the last download run, and the last week at a glance
    state_file = os.path.join(data_dir, f"{out_prefix}_brief_state.json")
    prev = None
    if os.path.exists(state_file):
        with open(state_file) as fh:
            prev = json.load(fh)
    live_all = ([e for e in episodes if not e["explained_by"]] + [e for e in ec_episodes if not e["explained_by"]]
                + [e for e in btc_episodes if not e["explained_by"]])
    dest_eps = dinfo.get("episodes", [])
    cur = {"episodes": {f"{e['who']}|{e['start']}": {"end": e["end"], "strength": e["strength"],
                                                      "peak": round(-e["peak_z"], 1)} for e in live_all},
           "dest": {f"{m['sym']}|{m['start']}": {"end": m["end"], "peak": round(m["z"], 1)} for m in dest_eps},
           "watch": sorted(f"{k}|{days[i]}" for i in range(n) if days[i] >= recent_cut for k, _, _ in watch_hits(i)),
           "nonec14": None if nz14[-1] is None else round(nz14[-1], 1)}
    flows_to = max([d for d in days if raw.get("btc", {}).get(d, {}).get("FlowInExNtv")
                    and raw.get("btc", {}).get(d, {}).get("FlowOutExNtv")], default="-")
    n_ok = sum(1 for a in raw if raw[a].get(newest, {}).get("PriceUSD"))
    B = [f"Exit monitor: data to {newest} ({n_ok}/{len(ASSETS)} coins priced that day; "
         f"BTC/ETH exchange flows to {flows_to})" + (f". Stale: {', '.join(stale)}" if stale else "")]
    if missing:
        B.append(f"No data for: {', '.join(missing)}")
    if newest >= FLOW_CAUTION[0]:
        B.append(f"Caution: exchange flows unreliable since {FLOW_CAUTION[0]}: {FLOW_CAUTION[1]}. "
                 "Flow-based support and objections may be wrong.")
    B.append("")
    if not prev:
        B.append("Changes since last run: no saved state yet; changes are listed from the next download run.")
    else:
        B.append(f"Changes since last run (data to {prev.get('data_to')}):")
        ch = []
        for k, e in cur["episodes"].items():
            who, start = k.split("|")
            old = prev.get("episodes", {}).get(k)
            nm = names.get(who, who)
            if not old:
                ch.append(f"  new episode: [{e['strength'].upper()}] {nm}, from {start}, peak {e['peak']}")
            else:
                if e["end"] != old["end"]:
                    ch.append(f"  episode extended: {nm} (from {start}) now to {e['end']}, peak {e['peak']}")
                if e["strength"] != old["strength"]:
                    ch.append(f"  rating changed: {nm} (from {start}) {old['strength']} -> {e['strength']}")
        for k, m in cur["dest"].items():
            sym, start = k.split("|")
            old = prev.get("dest", {}).get(k)
            if not old:
                ch.append(f"  new inflow episode: {sym}, from {start}, peak {m['peak']}")
            elif m["end"] != old["end"]:
                ch.append(f"  inflow episode extended: {sym} (from {start}) now to {m['end']}")
        for w in cur["watch"]:
            if w not in prev.get("watch", []):
                k, d = w.split("|")
                ch.append(f"  new watch-level day: {k} on {d}")
        a_, b_ = prev.get("nonec14"), cur["nonec14"]
        if a_ is not None and b_ is not None and (abs(b_ - a_) >= 2 or (a_ < 3) != (b_ < 3)):
            ch.append(f"  coins without elliptic curves, {GRADUAL_DAYS}-day score: {a_} -> {b_}")
        B += ch or ["  none"]

    def cell(v, w=7, dp=1):
        return f"{v:{w}.{dp}f}" if v is not None else f"{'-':>{w}}"

    def neg(z):
        return None if z is None else -z
    fin = {a: series(a, "FlowInExNtv") for a in ("btc", "eth")}
    fout = {a: series(a, "FlowOutExNtv") for a in ("btc", "eth")}
    B += ["", "Last 7 days (one-day scores; secp-Ed = secp256k1 lagging Ed25519; "
              "net = coins moved onto exchanges, negative = off)",
          f"  {'day':10} {'secp-Ed':>7} {'ETH':>6} {'XRP':>6} {'EC mkt':>7} {'EC drop':>7} {'non-EC':>7} "
          f"{'BTC-ETH':>7} {'BTC net':>10} {'ETH net':>10}"]
    for i in range(max(0, n - 7), n):
        nets = []
        for a in ("btc", "eth"):
            x, y = fin[a][i], fout[a][i]
            nets.append(f"{x - y:+10,.0f}" if None not in (x, y) else f"{'-':>10}")
        mk = f"{100 * (math.exp(market[i]) - 1):+6.1f}%" if market[i] is not None else f"{'-':>7}"
        B.append(f"  {days[i]} {cell(neg(exit_z['secp256k1'][0][i]))} {cell(neg(exit_z['eth'][0][i]), 6)} "
                 f"{cell(neg(exit_z['xrp'][0][i]), 6)} {mk} {cell(neg(ec_z1[i]))} {cell(nz1[i])} "
                 f"{cell(neg(b1[i]))} {nets[0]} {nets[1]}")
    last14 = [("secp-Ed", neg(exit_z["secp256k1"][1][-1])), ("ETH", neg(exit_z["eth"][1][-1])),
              ("XRP", neg(exit_z["xrp"][1][-1])), ("EC drop", neg(ec_z14[-1])), ("non-EC", nz14[-1]),
              ("BTC-ETH", neg(b14[-1]))]
    hi = [f"{k} {v:.1f}" for k, v in last14 if v is not None and abs(v) >= 3]
    B.append(f"{GRADUAL_DAYS}-day scores of 3+ (either sign) on {newest}: " + ("; ".join(hi) if hi else "none"))

    open_eps = sorted([e for e in live_all if e["end"] >= recent_cut], key=lambda e: e["end"], reverse=True)
    open_dest = [m for m in dest_eps if m["end"] >= recent_cut]
    B += ["", f"Open episodes (ending in the last 30 days): {len(open_eps) + len(open_dest)}"]
    for e in open_eps:
        span = e["start"] if e["start"] == e["end"] else f"{e['start']} to {e['end']}"
        B.append(f"  [{e['strength'].upper()}] {span}: {names.get(e['who'], e['who'])}, peak {-e['peak_z']:.1f}"
                 + ("; against: " + e["against"].split(" (z")[0] if e["against"] else ""))
    for m in open_dest:
        span = m["start"] if m["start"] == m["end"] else f"{m['start']} to {m['end']}"
        B.append(f"  {span}: {m['kind']} inflow into {m['sym']}, peak {m['z']:.1f}")
    older = [e for e in live_all if e["end"] < recent_cut]
    counts = {}
    for e in older:
        g = "family/coin" if e["who"] in FAMILIES or e["who"] in WATCH else e["who"]
        counts[g] = counts.get(g, 0) + 1
    older_dest = len(dest_eps) - len(open_dest)
    hist_txt = ", ".join(f"{v} {({'ec': 'all-curve', 'btc': 'Bitcoin-vs-Ethereum'}).get(k, k)}"
                         for k, v in sorted(counts.items()))
    B.append(f"Earlier: {hist_txt or 'none'}; {older_dest} inflow episodes. "
             f"Details in {out_prefix}_report_full.txt.")
    brief = "\n".join(B)
    with open(f"{out_prefix}_report.txt", "w") as fh:
        fh.write(brief + "\n")
    if save_state:
        with open(state_file, "w") as fh:
            json.dump({**cur, "data_to": newest}, fh, indent=1)
    print(report if (full or dest_windows) else brief)


def _chart(days, exit_z, out_prefix, th):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from datetime import datetime
    except ImportError:
        return False
    x = [datetime.fromisoformat(d) for d in days]
    fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
    for ax, j, title in ((axes[0], 0, "one-day exit"), (axes[1], 1, f"{GRADUAL_DAYS}-day exit")):
        for k, zz in exit_z.items():
            ax.plot(x, [max(-8, min(12, -v)) if v is not None else float("nan") for v in zz[j]],
                    lw=0.8, label=k)
        ax.axhline(th["sharp"] if j == 0 else th["gradual"], color="#c0392b", ls="--", lw=0.8)
        if j == 1:
            ax.axhline(th["gradual_sup"], color="#c0392b", ls=":", lw=0.8)
            ax.text(x[0], th["gradual_sup"] + 0.15, "dotted: counts if volume/activity/deposits agree",
                    fontsize=7, color="#c0392b")
        ax.set_ylabel("exit score")
        ax.set_title(f"{title} (above red line = abnormal)", fontsize=10, loc="left")
    axes[0].legend(fontsize=8, ncol=4)
    fig.tight_layout()
    fig.savefig(f"{out_prefix}_chart.png", dpi=130)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", default="2022-01-01", help="first day to download on the first run")
    ap.add_argument("--data", default="cm_data", help="cache folder")
    ap.add_argument("--events", help="CSV with date,label of known public events")
    ap.add_argument("--offline", action="store_true", help="skip downloading; analyse cache only")
    ap.add_argument("--cg-key", default=os.environ.get("CG_DEMO_KEY"),
                    help="optional free CoinGecko Demo API key (faster downloads); or set CG_DEMO_KEY")
    ap.add_argument("--calibrate", action="store_true",
                    help="set thresholds from a quiet baseline period and save them for later runs")
    ap.add_argument("--calib-end", default="2026-05-15",
                    help="last day of the baseline (default 2026-05-15, before AI-crypto concerns)")
    ap.add_argument("--target", type=float, default=1.0,
                    help="false episodes per year to allow in the baseline (default 1)")
    ap.add_argument("--dest-window", action="append", default=[], metavar="START:END",
                    help="compare all destination coins day by day over this span, "
                         "e.g. 2026-09-28:2026-10-08 (repeatable)")
    ap.add_argument("--full", action="store_true",
                    help="print the full report (it is always written to cm_report_full.txt)")
    a = ap.parse_args()
    if a.events and not os.path.isfile(a.events):
        sys.exit(f"Events file not found: {a.events!r}. Check the name, or leave out --events. Nothing was downloaded.")
    windows = []
    for w in a.dest_window:
        try:
            s_, e_ = (date.fromisoformat(x.strip()).isoformat() for x in w.split(":"))
        except ValueError:
            ap.error(f"--dest-window must be YYYY-MM-DD:YYYY-MM-DD, got {w!r}")
        windows.append((s_, e_))
    if not a.offline:
        print("Updating data from Coin Metrics ...")
        update(a.data, a.start)
        print("Updating post-quantum coins from CoinGecko (slow without a key: ~13 s per call) ...")
        update_dest(a.data, a.cg_key)
    analyse(a.data, a.events, calibrate=a.calibrate, calib_end=a.calib_end, target=a.target,
            dest_windows=windows, full=a.full, save_state=not a.offline)


if __name__ == "__main__":
    main()
