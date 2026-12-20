# AGENTS.md

## Purpose
Detect whether people with early knowledge that a signature algorithm has been broken (for example, inside an AI lab) move crypto assets before disclosure. Read `crypto_exit_monitor_report.md` first: it is the main deliverable and records the findings so far.

## Files
- `cm_monitor.py`: the monitor (Python 3.8+, standard library only; matplotlib optional).
- `pm_discover.py`: prediction-market discovery (Polymarket, Kalshi). Logs new markets on cryptography-breaking topics, weekly bursts and attention spikes. After each download it also times the big moves to the minute and lists new activity in AI labs' public maths repositories. Standard library only.
- `pm_repos.csv`: the GitHub repositories `pm_discover.py` watches (`repo,label`).
- `pm_watchlist.csv`: key markets shown in `pm_discover.py`'s brief (`label,platform,match`; the match text is looked for in the market question). Edit it to add or drop markets.
- Both scripts print a short brief (also in `cm_report.txt` / `pm_report.txt`) of what changed since the last download run; the full reports are in `cm_report_full.txt` / `pm_report_full.txt` (`--full` prints them).
- `events.csv`: known public events (`date,label,scope`). Used to label episodes. `scope` lists, separated by `;`, which coins an event can explain: `secp256k1`, `Ed25519`, `eth`, `xrp`, `btc` (Bitcoin against Ethereum), `ec` (the all-curve test), `dest`, `families` (all but `dest`) or `all`. Blank means all.
- `cm_calibration.json`: thresholds from `--calibrate`.
- Generated, untracked: `cm_data/` (cache), `cm_report.txt`, `cm_scores.csv`, `cm_dest_scores.csv`, `cm_episodes.csv`, `cm_chart.png`, `cm_report_full.txt`, `cm_data/cm_brief_state.json` (the brief's memory), `pm_data/` (cache, including `timing.json` and `repos.json` from the latest download), `pm_report.txt`, `pm_report_full.txt`, `pm_markets.csv`.
- other files may also be in the directory but not form part of the project

## Running
```
python3 cm_monitor.py --events events.csv                       # download new data and report
python3 cm_monitor.py --offline --events events.csv             # re-analyse the cache only
python3 cm_monitor.py --offline --dest-window 2026-09-28:2026-10-08   # compare destination coins over a span
python3 cm_monitor.py --offline --calibrate --events events.csv # recalibrate thresholds (rarely)
python3 pm_discover.py --events events.csv                       # prediction-market discovery (add --backfill on the first run)
python3 pm_discover.py --offline --events events.csv             # re-report from its cache
python3 pm_discover.py --timeline kalshi:TICKER --from 2026-12-20T00:30 --to 2026-12-20T01:30   # one market, minute by minute
```
Downloads need network access to community-api.coinmetrics.io and api.coingecko.com (and gamma-api.polymarket.com, data-api.polymarket.com, api.elections.kalshi.com and api.github.com for `pm_discover.py`). Sandboxed agents often can't reach CoinGecko. If you can't, change the code, test it with `--offline`, and ask the user to run the online update.

## Conventions
- **Aggregate and anonymous data only.** Never identify or track individual people's wallets or trading accounts.
  - Anonymous public trade feeds are allowed: each trade's time, price, size and side, with no account or wallet field (Kalshi's `/markets/trades`).
  - Feeds that name traders are not used. Polymarket's trade feed (`data-api.polymarket.com/v2/trades`) gives each trader's wallet, so Polymarket moves are timed from its price history instead.
  - No order books or account data.
  - On-chain lookups are limited to transactions already named in public reporting (to time them), never to following an address's owner.
- **Free data only.** The monitor must run on a laptop with free public APIs.
- **Scope every new event narrowly.** For about three weeks after an event, it hides family-exit episodes in its scope from the "unexplained" list. Give it only the coins it plausibly affects (for example, `dest` for a lattice-only result). Destination-coin episodes are never hidden, only labelled.
- **Destination coins:** QRL and MCM are hash-based. ABEL, QTC and CELL are lattice-based, and most CELL trades as an ERC-20/BEP-20 token. Comparing hash-based with lattice-based coins separates a lattice break from an elliptic-curve break.
- **Report writing:**
  - Give dates and times in UTC.
  - Decode X post times from post IDs (`(id >> 22) + 1288834974657` ms).
  - Time announcements by their first Hacker News submission (exact UTC `created_at` from hn.algolia.com's search API), and on-chain moves by when a node first received the transaction (blockchain.com's `rawtx` `time`). Treat every such time as an upper bound.
  - Separate verified facts from claims and inferences, and cite sources in the report's Sources section.
  - Keep conclusions cautious: a market move is never proof of advance knowledge.
- **Git:** commit only when asked. Commit the report and code, not the generated outputs.

## Investigating a signal
The scripts flag; confirming means timing the move against the first public trace of the news. An early-looking move can be a reaction to a trace that came before the headline: OpenAI's Birch and Swinnerton-Dyer markets moved 38 minutes before the first post on X, but about 3 minutes after the proof was committed to its public repository.

1. **Time the move.** The `pm_discover.py` brief gives the minute a big move began. For more detail, use `--timeline`, or the sources below. For coins, use the cm full report's daily scores; there is no free minute-level source in the project yet.
2. **Find the first public trace.** Check each of these, and take the earliest:
   - a GitHub push, branch, pull request or commit;
   - a preprint;
   - the first Hacker News submission;
   - an X post (decode its ID);
   - a news report;
   - an on-chain transaction.
3. **Compare.** A move that starts after the first trace is a reaction, even if it precedes the announcement. Only a move that precedes every trace you can find is worth reporting as unexplained. Even then, say it isn't proof of advance knowledge.
4. **Record** the times, with their sources, in the report.

Follow-up sources (free, no keys unless noted; all times UTC):

| Source | Endpoint | What it gives |
|---|---|---|
| Kalshi trades | `api.elections.kalshi.com/trade-api/v2/markets/trades?ticker=T&min_ts=&max_ts=` | Every anonymous trade, to the microsecond. |
| Kalshi candles | `.../series/S/markets/T/candlesticks?start_ts=&end_ts=&period_interval=1` (or 60, 1440) | Minute, hour or day prices and volume. The series `S` is the ticker's first part. |
| Polymarket price history | `data-api.polymarket.com/v2/prices-history?token_id=&start=&end=&bucket_seconds=60` | Minute prices. `token_id` is the first of the market's `clobTokenIds` in the Gamma API. The old `clob.polymarket.com/prices-history` answers 410. |
| GitHub | `api.github.com/repos/O/R/` + `commits`, `commits/SHA`, `pulls?state=all`, `events`, `issues/N/timeline` | Commit author and committer times are the committer's own clock. Event, branch and pull-request times are GitHub's. The events feed keeps only the last 300 events and can be filled by stars. A commit that was pushed and later replaced is still readable by its SHA. 60 requests an hour without a token. |
| alphaXiv | `www.alphaxiv.org/abs/...` (web page) | Copies preprints from labs' repositories and names the source commit. That can reveal an early, since-replaced commit. Gives the date only. |
| Hacker News | `hn.algolia.com/api/v1/search_by_date?query=...&tags=story` | Exact `created_at` of each submission. The earliest is an upper bound for when news was public. |
| arXiv | `export.arxiv.org/api/query?search_query=cat:math.NT+AND+all:...&sortBy=submittedDate` | Preprints with submission times. Watch `math.NT`, `math.AG`, `cs.CR` and `quant-ph`. |
| IACR ePrint | `eprint.iacr.org/rss/rss.xml`; paper pages | Cryptography preprints, where an attack on a curve or a lattice scheme would likely appear first. |
| X | post ID → `(id >> 22) + 1288834974657` ms | Post time, from a status URL in news coverage. |
| mempool.space | `mempool.space/api/tx/TXID`, `/api/blocks/...` | Transaction and block times for publicly reported moves. |
| blockchain.info | `blockchain.info/rawtx/TXID` (`time` = first seen by its node) | The same, as an upper bound. `api.blockchain.info` and `www.blockchain.com` are not on the allowlist. |
| News and analysts | web search | The cause. Record what was reported, not what was guessed. |
