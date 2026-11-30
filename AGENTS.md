# AGENTS.md

## Purpose
Detect whether people with early knowledge that a signature algorithm has been broken (for example, inside an AI lab) move crypto assets before disclosure. Read `crypto_exit_monitor_report.md` first: it is the main deliverable and records the findings so far.

## Files
- `cm_monitor.py`: the monitor (Python 3.8+, standard library only; matplotlib optional).
- `events.csv`: known public events (`date,label`). Used to label episodes.
- `cm_calibration.json`: thresholds from `--calibrate`.
- `check_coinmetrics.py`, `coinmetrics_catalog.csv`: check which Coin Metrics Community metrics are available.
- Generated, untracked: `cm_data/` (cache), `cm_report.txt`, `cm_scores.csv`, `cm_dest_scores.csv`, `cm_episodes.csv`, `cm_chart.png`.

## Running
```
python3 cm_monitor.py --events events.csv                       # download new data and report
python3 cm_monitor.py --offline --events events.csv             # re-analyse the cache only
python3 cm_monitor.py --offline --dest-window 2026-09-28:2026-10-08   # compare destination coins over a span
python3 cm_monitor.py --offline --calibrate --events events.csv # recalibrate thresholds (rarely)
```
Downloads need network access to community-api.coinmetrics.io and api.coingecko.com. Sandboxed agents often can't reach CoinGecko. If you can't, change the code, test it with `--offline`, and ask the user to run the online update.

## Conventions
- **Aggregate data only.** Never identify or track individual people's wallets.
- **Free data only.** The monitor must run on a laptop with free public APIs.
- **Don't add events.csv dates near a live investigation.** Listed events hide nearby family-exit episodes from the "unexplained" list. Destination-coin episodes are never hidden.
- **Destination coins:** QRL and MCM are hash-based. ABEL, QTC and CELL are lattice-based, and most CELL trades as an ERC-20/BEP-20 token. Comparing hash-based with lattice-based coins separates a lattice break from an elliptic-curve break.
- **Report writing:**
  - Give dates and times in UTC.
  - Decode X post times from post IDs (`(id >> 22) + 1288834974657` ms).
  - Separate verified facts from claims and inferences, and cite sources in the report's Sources section.
  - Keep conclusions cautious: a market move is never proof of advance knowledge.
- **Git:** commit only when asked. Commit the report and code, not the generated outputs.
