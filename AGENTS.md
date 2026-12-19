# AGENTS.md

## Purpose
Detect whether people with early knowledge that a signature algorithm has been broken (for example, inside an AI lab) move crypto assets before disclosure. Read `crypto_exit_monitor_report.md` first: it is the main deliverable and records the findings so far.

## Files
- `cm_monitor.py`: the monitor (Python 3.8+, standard library only; matplotlib optional).
- `pm_discover.py`: prediction-market discovery (Polymarket, Kalshi). Logs new markets on cryptography-breaking topics, weekly bursts and attention spikes. Standard library only.
- `pm_watchlist.csv`: key markets shown in `pm_discover.py`'s brief (`label,platform,match`; the match text is looked for in the market question). Edit it to add or drop markets.
- Both scripts print a short brief (also in `cm_report.txt` / `pm_report.txt`) of what changed since the last download run; the full reports are in `cm_report_full.txt` / `pm_report_full.txt` (`--full` prints them).
- `events.csv`: known public events (`date,label,scope`). Used to label episodes. `scope` lists, separated by `;`, which coins an event can explain: `secp256k1`, `Ed25519`, `eth`, `xrp`, `btc` (Bitcoin against Ethereum), `ec` (the all-curve test), `dest`, `families` (all but `dest`) or `all`. Blank means all.
- `cm_calibration.json`: thresholds from `--calibrate`.
- Generated, untracked: `cm_data/` (cache), `cm_report.txt`, `cm_scores.csv`, `cm_dest_scores.csv`, `cm_episodes.csv`, `cm_chart.png`, `cm_report_full.txt`, `cm_data/cm_brief_state.json` (the brief's memory), `pm_data/` (cache), `pm_report.txt`, `pm_report_full.txt`, `pm_markets.csv`.
- other files may also be in the directory but not form part of the project

## Running
```
python3 cm_monitor.py --events events.csv                       # download new data and report
python3 cm_monitor.py --offline --events events.csv             # re-analyse the cache only
python3 cm_monitor.py --offline --dest-window 2026-09-28:2026-10-08   # compare destination coins over a span
python3 cm_monitor.py --offline --calibrate --events events.csv # recalibrate thresholds (rarely)
python3 pm_discover.py --events events.csv                       # prediction-market discovery (add --backfill on the first run)
python3 pm_discover.py --offline --events events.csv             # re-report from its cache
```
Downloads need network access to community-api.coinmetrics.io and api.coingecko.com (and gamma-api.polymarket.com and api.elections.kalshi.com for `pm_discover.py`). Sandboxed agents often can't reach CoinGecko. If you can't, change the code, test it with `--offline`, and ask the user to run the online update.

## Conventions
- **Aggregate data only.** Never identify or track individual people's wallets. `pm_discover.py` reads market listings only: no trades, order books or account data.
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
