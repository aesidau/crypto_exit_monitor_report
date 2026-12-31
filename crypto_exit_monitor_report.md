# Can market data reveal a secret break in crypto's signature algorithms?

*An experiment in detecting early "exits" from vulnerable cryptography, using free public data. Coin data to 30 December 2026; prediction-market data to 07:36 UTC on 31 December 2026.*

## Summary

- **Question.** If someone privately discovered how to break a signature algorithm that cryptocurrencies rely on, would the people who knew move their holdings before the news became public, and could that be seen in public data?
- **Approach.** A free monitor (`cm_monitor.py`) that runs on a laptop. It groups coins by the signature algorithm that secures them, looks for money leaving one group relative to the others, and watches for buying in the few coins that use no elliptic curves at all.
- **Result 1: no exit from one family until after the warnings.** From mid-May to 4 December no signature family showed an exit that clears the calibrated thresholds (the nearest was secp256k1's 5.7 on 4 December, against 6.8). The first came on 5 December, the day Anthropic and OpenAI confirmed their discoveries (Result 7).
- **Result 2: one notable signal, in the destination coins.** QRL, a small coin secured by hash-based signatures, rose about 36% beyond the market between 30 September and 6 October 2026. That was before 7 October, when Ethereum Foundation researcher Justin Drake publicly warned that AI could break the cryptography behind most wallets. QRL had no project news at the time, and it is the only stretch of sustained, news-free buying in the year of data. It is consistent with early positioning by a small group, but it does not prove advance knowledge.
- **The signal was not QRL's alone.** On 2 October, Abelian, Cellframe and the newly listed Quantus also jumped 11–78% beyond the market, and Quantus had been climbing since 27 September. That points to a sector-wide move. A news search found public explanations for the timing: Vitalik Buterin's 27 September essay putting quantum-safe cryptography on Ethereum's roadmap, OpenAI's widely trailed AI-maths release, and Quantus's own listing run. Early October now looks more like a narrative trade than insider positioning.
- **Result 3: the November "AI lab broke cryptography" rumours left no exit in the data.** The rumours started on 15 November. Scott Aaronson then wrote that he is "virtually certain" AI labs hold unreleased cryptanalysis results. Neither moved the signature families, and money didn't flow into post-quantum coins. Bitcoin's fall started two weeks before the first rumour, which itself was offered as an explanation for falling prices.
- **Result 4: the result is a quantum attack on structured lattices, not elliptic curves (published 30 November).** Anthropic's lead paper, "Galactic quasi-polynomial quantum algorithms for integral and module lattices", gives a quasi-polynomial *quantum* algorithm for module lattices over power-of-two cyclotomic rings, the structure behind ML-KEM and ML-DSA. It is impractical at deployed parameters and doesn't touch the elliptic curves securing Bitcoin and Ethereum. Before the news broke, the market showed no sign that anyone had acted on it. Once the title leaked, the market bought hash-based QRL (+34.7% beyond the market on 30 November) but didn't sell the lattice coins or the signature families.
- **Prediction markets: nothing to bet on, and new markets followed the rumours.** No Polymarket or Kalshi contract paid out on a theoretical quantum attack on lattices, so insiders had nothing to trade there. A new tool, `pm_discover.py`, logs new markets on these topics. Its first full run found that new markets on factoring, RSA and P vs NP were created within hours to a day of each public rumour, never before one. No market on lattices, the subject of the actual result, was created until 3 December, three days after the result was published. The liquid Satoshi-coins markets (US$6.3M traded on Polymarket and 1.5 million contracts on Kalshi), which would pay out first under an elliptic-curve break, drifted down through the rumours.
- **Result 5: a US government warning about unpublished results, then the first dormant-coin moves (2–3 December).** On 2 December the NSA, CISA and the White House cyber office said US AI labs had privately disclosed discoveries affecting cryptography *in use*, without naming any algorithm. A leading cryptographer reads this as a likely classical attack on 256-bit elliptic curves; that is an inference, not confirmed. On 3 December, coins dormant since 2009 started moving to addresses that hide their public keys: the "type 1" defence this report describes. Reports count at least 13 such 50 BTC block rewards plus a 799 BTC wallet. The first was broadcast at 04:25 UTC, about an hour after the AI and tech companies' joint statement and Cloudflare's CEO saying they had been briefed, and about 12.5 hours after the government releases. Prediction markets on Satoshi's coins and RSA rose only after those on-chain moves. If both 256-bit curve families are hit, the monitor's main family comparison can't see it; the all-curve test added on 3 December covers that case (see "December 2026").
- **Result 6: on 3–4 December the market reacted the way an elliptic-curve break would predict, but only after the warnings.** On 3 December Bitcoin fell 10.1% while the median elliptic-curve coin fell 2.5%; after market adjustment it fell 8.5% while Ethereum, on the same curve, rose 0.6% (a strong episode in a new Bitcoin-against-Ethereum test). A net 20,300 BTC moved onto exchanges, about four times the day before, and a net 27,500 BTC more on 4 December. Every coin without elliptic curves was bought: QRL +49%, Cellframe +156% and Abelian +24% beyond the market (basket score 10.9, the highest in the data). On 4 December every elliptic-curve coin but Algorand fell, by a median of 15.1%: the biggest broad fall the all-curve test has found (score 8.3). The coins without elliptic curves held up and Bitcoin exchange deposits rose, with nothing against, so it is rated strong: the first all-curve episode rated above weak. New prediction markets opened from 14:43 UTC on 3 December, including the first on breaking secp256k1 (18:00) and on breaking ML-KEM (20:02). By 5 December traders put 44.5% on the briefing Cloudflare's CEO described proving to be an elliptic-curve weakness (18% for RSA), and 57% on secp256k1 being broken by the end of 2027, though that market is tiny. None of this started before the 2 December government statements, and coverage of 4 December also cites an AI-stock sell-off and a weak US jobs report.
- **Result 7: on 5 December the market sold Bitcoin's and Ethereum's curve, not elliptic curves in general.** Anthropic and OpenAI said in a joint statement (public by 17:22 UTC) that their researchers had separately found weaknesses in cryptography in use today, without naming an algorithm. Bruce Schneier had reported the day before that a source told him P-256 was broken, and the Wall Street Journal reported that cryptographers link it to P-256 (secp256r1), a NIST curve that blockchains don't use. That day the secp256k1 coins fell (median −4.7%, Ethereum −6.5%) while the Ed25519 coins were flat (median +0.6%): the family test's first episode since the baseline years (score 6.9, rated strong). The coins without elliptic curves were bought for a third day. In the prediction markets, a wallet that Arkham had tagged as Satoshi's moved 50 BTC (Arkham later said an early miner moved it), and the Satoshi market traded US$10.9 million in a day. Traders put 92.5% on the finding proving to be Anthropic's. All of this followed the public news. The split reversed the next day: on 6 December the secp256k1 coins led a 7.3% rebound.
- **Result 8: the weakness was known privately from October, and the monitor shows no large exit in that window.** The New York Times reported on 7 December that Anthropic found a weakness in elliptic-curve cryptography in October and OpenAI essentially replicated it in November, and that the NSA asked both to keep the work in small teams. That is the scenario this project was built for. From 1 October to 1 December no family exit came near the thresholds (highest one-day secp256k1 score 2.9, against 6.8), Bitcoin didn't fall behind Ethereum (2.6), the one broad fall (14 November) looked like an ordinary sell-off, and Bitcoin kept leaving exchanges on net every month. Two weak leads remain: a one-day spike in withdrawals from exchanges on 29 October, in both Bitcoin (score 7.7) and Ethereum (8.0), and repeated buying of Abelian through October on little volume. A group kept small, as the NSA asked, is exactly what aggregate data can't see. The circle of people told is widening: OpenAI and Anthropic gave the House Homeland Security Committee a classified briefing on 9 December, and Senate committees have asked for one. Each briefing creates a new group with non-public information, and a new window to watch (see "Who has been told, and when").
- **Result 9: the weakness is moving into public research.** On 15–16 December a Tsinghua University researcher, Kaiyi Zhang, published a classical algorithm for the elliptic-curve discrete logarithm problem, developed with OpenAI's newest model. It is theoretical: it beats the best known method only for keys longer than 256 bits, and hasn't been reviewed. Reporting says Anthropic's researchers put the cost of exploiting the labs' weakness at hundreds of millions to billions of dollars. CryptoQuant reports that Bitcoin held at addresses with visible public keys fell by 919,000 BTC as coins moved: type 1 defence at scale, after the warnings. Bitcoin kept falling behind Ethereum (−13.5% against +1.6% beyond the market over 14 days to 15 December), and prediction markets now put a Bitcoin quantum-resistant upgrade by March 2027 at 6% against 84% for Ethereum's by the end of 2027. Exchanges are now doing the same with their own Bitcoin: Upbit, Binance (about 340,500 BTC by one estimate), Coinbase and Bitget are moving cold storage to addresses whose public keys have never been exposed, some until the end of March 2027. That is type 1 defence on a very large scale, done openly, and it makes the monitor's exchange-flow signals unreliable until then.
- **Result 10: a rally on public research, and one unexplained prediction-market move (22 December).** Bitcoin rose 7.0% and Zcash 28.8% on 22 December after Anthropic published cryptography notes by its model Claude, including one on a proposed Bitcoin upgrade. That is a reaction to public news, and the opposite of an exit. Earlier that day, at 14:41 UTC, Polymarket's "briefing was an elliptic-curve weakness" market began rising from about 55%, four hours before the notes' commit time. It reached 99.5% at 23:31. No public trigger has been found for either step, coin prices barely moved at 14:41, and no new official confirmation of an elliptic-curve weakness was found at the time (US agencies named elliptic curves on 30 December: Result 11). The move is recorded as unexplained, which is not evidence of advance knowledge. The market has since settled Yes, but its rules accept press reports that rely on unnamed sources, so that isn't official confirmation (see "20–24 December" and "24–26 December").
- **Result 11: US agencies named the algorithms on 30 December, and the monitor shows no exit beforehand.** Five agencies, including the NSA and NIST, said discoveries by US AI labs put some public-key cryptography at risk. They called pairing-based cryptography, DSA and deprecated Diffie-Hellman groups the most vulnerable, and said prime-field elliptic curves other than P-384 and P-521, such as P-256 and Ed25519, should be replaced quickly. Bitcoin's secp256k1 isn't named, but it falls in that category. So both of the monitor's main coin families are affected, and the all-curve test now matters more than the family comparison. Up to 30 December no score came near its threshold, and the coins without elliptic curves weren't being bought. Bitcoin rose after the statement, helped by an agreement between Bitcoin developers the same day (see "28–31 December").
- **Main limitation.** A small group moving its own assets is mostly invisible in aggregate market data. The monitor can only rule out large, broad exits.

## 1. The problem

### Background

Through 2026, several developments raised concern that the mathematics securing cryptocurrencies could be weakened:

- In July 2026, Anthropic reported that one of its models had found improved attacks on cryptographic algorithms: a post-quantum signature candidate (HAWK) and reduced versions of AES. Anthropic stated that the findings did not affect any production systems.
- Estimates of the quantum computing resources needed to break elliptic-curve cryptography (ECC) fell sharply during 2025–2026.
- On 7 October 2026, Justin Drake publicly urged the industry to plan for "bunker mode": moving funds to fresh addresses whose public keys have never been revealed. His concern was that AI might break ECDSA before quantum computers do. The warning drew a mix of support and pushback.

Bitcoin, Ethereum and most other chains rely on a small number of elliptic curves. If one were broken privately, the people who knew would have a strong incentive to protect their own holdings first.

### Hypothesis

People who learn of a coming break would move their crypto away from the vulnerable algorithm before disclosure. If enough value moves, it should show up in public market data. Large holders who still believe in crypto might prefer more robust coins over leaving crypto entirely.

### Two kinds of vulnerability

How people would protect themselves depends on which kind of exposure they fear:

| Type | What is exposed | Defence | Visible as |
|---|---|---|---|
| **1. At rest** | Coins on addresses whose public key is already published on-chain (for example after the address has spent) | Move to a fresh address that shows only a hash of its key. This stays on the same chain and algorithm. | Movements on-chain. These are hard to tell apart from theft, because both look like exposed coins moving to new addresses. |
| **2. In flight** | Every spend publishes the public key while the transaction waits to be confirmed. An attacker who can derive the private key within minutes can redirect the funds. | **No address on that chain is safe.** The only defence is to leave the algorithm: sell, or move into assets secured differently. | Price and flow patterns: one algorithm family sold off relative to others, plus buying in alternatives. |

This project focuses on **type 2**, because it forces an exit that markets can register. Public "bunker mode" advice addresses type 1, so a type 2 exit cannot be explained by that advice.

## 2. Approach

### Principles

- **Aggregate only.** The monitor measures whole markets and networks. It does not try to identify or track individuals' wallets, which would mean de-anonymising private people.
- **Free data, laptop-scale.** Everything runs from free public APIs on an ordinary laptop.
- **Calibrated against history.** Thresholds are set from a period when no such exit should exist, so that a flag means "unusual against real market history".

### Approaches considered

| Approach | What it detects | Why not chosen as the main tool |
|---|---|---|
| On-chain migration from exposed-key addresses (BigQuery, about US$30–100 a month) | Type 1 defensive moves | Cost. It also confuses defensive moves with theft. |
| "Canary" bounty addresses with deliberately exposed keys, one set per algorithm | Anyone actually *using* a break | Complementary rather than competing. It detects use of the capability, not quiet knowledge of it. |
| **Market-level type 2 monitor** (chosen) | Money leaving one algorithm family | Free and broad. Its weakness is sensitivity (see Limitations). |
| **Destination watch** (added) | Buying in coins that use no elliptic curves | Tiny markets make small flows visible. |
| **Prediction markets** (added, `pm_discover.py`) | New Polymarket and Kalshi markets on cryptography-breaking topics, and attention spikes in existing ones | Insiders can only profit where a contract pays out on their secret, and few do (see "Prediction markets"). New markets are still a cheap rumour signal. |

### Timing public events

Official pages often give a date but no time, so "before or after the news" is settled with public timestamps. **Hacker News** submissions have exact UTC times through its free search API (hn.algolia.com), and the first submission of a link is taken as the latest time it was public. **X post times** are decoded from post IDs (`(id >> 22) + 1288834974657` milliseconds since 1970); this was checked against posts whose times were reported. **On-chain moves** use the time a transaction was first received by a node (blockchain.com's API), with the block time as a cross-check. Each gives an upper bound: the release or decision may have come earlier.

**Repositories and preprints.** AI labs now publish maths results in public GitHub repositories before announcing them. The first push is then the first public trace, and markets react to it rather than to the announcement (see "19–21 December"). GitHub records exact times for pushes, branches and pull requests. Commit times come from the committer's own clock. alphaXiv, arXiv and IACR ePrint date preprints. `AGENTS.md` ("Investigating a signal") lists every follow-up source and the steps for confirming a signal: time the move, find the earliest public trace, and compare.

## 3. The tool: `cm_monitor.py`

### Data sources (all free)

- **Coin Metrics Community API.** No key needed. Daily price, trading volume, active addresses and transfers, plus exchange inflows, outflows and balances for Bitcoin and Ethereum, with full history.
- **CoinGecko public API.** No key needed, though a free Demo key is faster. Daily price and volume for the destination coins, limited to the last 365 days.

### Coins grouped by signature algorithm

| Group | Coins | Note |
|---|---|---|
| secp256k1 (ECDSA/Schnorr) | BTC, LTC, DOGE, BCH, DASH, ZEC, TRX, BNB | Zcash's transparent addresses use secp256k1 |
| Ed25519 | SOL, ADA, XLM, ALGO, NEAR, DOT, APT, SUI, XTZ | Polkadot uses the closely related sr25519 |
| Watched on their own | ETH, XRP | ETH: secp256k1 accounts and BLS12-381 validators. XRP: either key type |
| Destinations (no elliptic curves) | QRL, MCM (hash-based); ABEL, QTC, CELL (lattice-based) | Small markets. Quantus (QTC) launched 9 Sep 2026. Most Cellframe (CELL) trades as an ERC-20/BEP-20 token, still held under secp256k1 keys |

### How it detects an exit

1. **Market adjustment.** Each coin's daily return has its usual sensitivity to the overall market (its beta, from the previous 180 days) removed. Otherwise high-risk altcoins, which swing harder in every rally and crash, would look like they were being "exited" whenever the market moved.
2. **Family comparison.** Each family's median coin is compared with the other family. Using the median means a single coin's surge, such as NEAR's 187% in September 2026, cannot move the whole group.
3. **Two speeds.** It checks a sharp one-day move and a gradual move summed over 14 days, since informed holders would likely move steadily.
4. **Breadth.** At least 60% of a family's coins must be lagging.
5. **Robust scoring.** Each day is scored against the median and spread of the previous 180 days only, so a spike cannot hide in its own baseline.
6. **Supporting evidence:** heavier trading volume, more on-chain activity, or more coins deposited to exchanges (an exit means selling).
7. **Evidence against:** rising withdrawals to self-custody, which suggests a type 1 response instead.
8. **Ratings.** Strong means two supporting signals and nothing against. Moderate means one supporting signal. Weak means price alone, or evidence against.
9. **Events.** A list of known public events (crashes, rallies, warnings) labels flags that have an ordinary explanation. Each event can be scoped to the coins it plausibly affects (`secp256k1`, `Ed25519`, `eth`, `xrp`, `dest`; blank means all), so a lattice-only result doesn't hide elliptic-curve exits for the three weeks after it. Destination-coin episodes are never hidden. The report says whether buying started *before* or *after* the nearest event.
10. **All elliptic curves at once** (added 3 December). If secp256k1 and Ed25519 are weakened together, steps 1–2 cancel out: both families fall, and the fall is treated as an ordinary crash. So the monitor also surfaces broad falls of the elliptic-curve market itself, meaning the median of all 19 coins: a one-day robust score of 4 or more, or 3 or more over 14 days. That happens about 3.8 times a year, mostly in ordinary crashes. Each fall is then rated by whether the coins with no elliptic curves held up beyond their usual market sensitivity (a basket score of 2 or more), plus heavier trading volume and Bitcoin and Ethereum exchange deposits. If those coins fell too, that counts against: it looks like an ordinary sell-off. This test runs separately from the family test and its calibration. Its episodes are listed in their own section and in `cm_episodes.csv` (`who = ec`). Events with scope `ec` (or blank) label them.
11. **Bitcoin against Ethereum** (added 5 December). Both use secp256k1, so Bitcoin falling behind Ethereum, each adjusted for market sensitivity, points to a worry about Bitcoin itself (its dormant coins with exposed keys, or a slow upgrade) rather than about the curve. The family test barely registers this, because a family is its median coin. The monitor surfaces a one-day or 14-day robust score of 4 or more, but only when Bitcoin itself fell beyond the market and accounts for at least half the gap, so Ethereum rallying on its own news (ETF filings, say) doesn't count. In the calibration baseline that happened about 0.5 times a year, both in January 2024 after the spot Bitcoin ETFs were approved. Ratings use Bitcoin's trading volume and exchange deposits; withdrawals to self-custody count against. Events with scope `btc` label it.
12. **Watch level** (added 5 December). Family and single-coin exit scores of 5.0 or more that aren't part of an episode are listed separately, with how often that happened in the baseline: about 3.0 times a year, often in ordinary crashes. The calibrated thresholds still define an episode; the watch list only means "look closer".

### Destination watch

QRL, Mochimo and Abelian use no elliptic curves. A holder who believed ECC was broken but wanted to stay in crypto would have few places to go, and these markets are tiny: QRL trades well under US$1 million on a typical day. The monitor flags buying beyond what the market explains, requires trading volume to rise too, and checks whether a family exit was happening at the same time.

### Calibration

Data before 15 May 2026 predates the AI-cryptanalysis concerns, so any "exit" there is treated as a false alarm. Calibration raises the family thresholds together until that baseline produces no more than about one family episode per year. Events are ignored during calibration, so that a hand-picked list of explanations cannot flatter the result.

**Result:** thresholds had to rise by 70%. A one-day or 14-day family score of 6.8 now counts as abnormal, or 5.1 for a 14-day move with supporting signals. The baseline (August 2022 to May 2026) then produced 0.81 false family episodes per year. Crypto returns have very fat tails, so ordinary rotations between groups of coins happen several times a year.

**Ethereum and XRP** (thresholds changed 22 December). A one-day score of 6.8, or a 14-day score of 4.5, now counts as abnormal, and only with supporting evidence. Before, both used 7.65: a starting value of 4.5 raised by the same 70% as the families.
- **Why:** neither coin has reached 7.65 since the baseline began in August 2022. In the baseline, the highest one-day scores were 6.2 (ETH) and 7.6 (XRP), and the highest 14-day scores 3.8 and 3.7.
- **Cost:** one more false episode in the baseline (XRP, 18 July 2024), which brings the total to 1.07 a year including the families. The 14-day threshold adds none.
- **Effect on the findings:** none. Since 15 May 2026 the highest scores are 4.2 one-day and 2.9 over 14 days for ETH, and 5.5 and 3.5 for XRP.
- **Recalibration:** these two thresholds are fixed, and `--calibrate` counts family episodes only. Counting the XRP episode would raise the family threshold to 7.6 and drop the 5 December episode (6.9).
- **Caveat:** the values were chosen and tested on the same history, so the true false-alarm rate may be higher.

### Usage

```
python3 cm_monitor.py --events events.csv               # update data and report
python3 cm_monitor.py --offline --calibrate --events events.csv   # one-off calibration
python3 cm_monitor.py --events events.csv --dest-window 2026-09-28:2026-10-08   # compare all destination coins over a span
```

It prints a short brief (added 19 December), also written to `cm_report.txt`: data status, what changed since the last download run, the last 7 days of one-day scores with Bitcoin's and Ethereum's net exchange flows, 14-day scores of 3 or more, and open episodes. The full report goes to `cm_report_full.txt` (`--full` prints it). It also writes `cm_episodes.csv`, `cm_scores.csv` and `cm_dest_scores.csv`, plus a chart if matplotlib is installed. Run it daily with cron or Task Scheduler.

### Validation

The tool was tested on synthetic data with planted scenarios. It caught:

- a slow secp256k1 exit with rising exchange deposits (rated strong);
- a one-day Ed25519 exit (moderate);
- an exit accompanied by rising withdrawals (rated weak, as type 1);
- a destination inflow during a family exit.

It correctly ignored:

- market-wide crashes and rallies, even with the Ed25519 coins made 60% more market-sensitive;
- a single-coin crash and a single-coin month-long surge;
- a lone withdrawal spike;
- a lone destination pump, which it labelled as coin news.

The all-curve test (3 December) was checked by planting a 12% fall of every elliptic-curve coin on 3 December into the real data:
- **Coins with no elliptic curves rise 10%:** surfaced as moderate, with "held up or rose" (basket score 4.6, 4/4 up) as support.
- **They stay flat:** surfaced as weak, price only (basket score 1.2). These coins are too noisy for merely holding flat to count as evidence; they have to be bought.
- **They fall 20%:** surfaced as weak, with "looks like an ordinary sell-off" against it (basket score −6.7).

On real history it surfaces 20 broad falls since March 2022. Six are labelled by `events.csv`. The 14 others, including 14 November 2026 (−11%), are rated weak. Before late 2025 there are no prices for the coins without elliptic curves, so those episodes are marked "no data yet on coins without elliptic curves". The family results didn't change.

## 4. Results

### Signature families: no large exit until 5 December

- **After the baseline (15 May to 28 November 2026):** no episode clears the calibrated thresholds. That period includes the Zcash Orchard flaw (29 May), Anthropic's July post, and the bunker-mode warning (7 October). Before December the highest one-day family scores were Ed25519's 5.1 on 21 August, during the altcoin rally led by XRP and Zcash, and secp256k1's 3.6 on 25 September, during the altcoin rotation. On 3 and 4 December secp256k1 reached 3.6 and 5.7, still below the thresholds. On 5 December it reached 6.9, the first episode since the baseline years (see "December 2026").
- **The remaining baseline episodes** match ordinary market events: the Celsius-era crash (June 2022), the January 2023 altcoin rebound, and the Solana-led rally and reversal of late 2023.
- **Before calibration**, the 2026 flags were also ordinary market events:
  - the 5 February crash, when Bitcoin recorded its largest-ever realised loss;
  - the late-August rally, led by XRP and Zcash;
  - the September altcoin rotation.

### Destination coins: one notable signal

The monitor flagged three inflows into the coins that use no elliptic curves:

| Date | Coin | Peak score | Nearest public event |
|---|---|---|---|
| 31 March 2026 | QRL | 6.5 | Google Research whitepaper on the quantum threat to Bitcoin, the same day |
| 7 October 2026 | QRL | 8.5 | Drake's "bunker mode" warning, the same day |
| 16 October 2026 | ABEL | 13.0 | Nine days after the warning |

All three followed public news. That confirms the destination watch registers real cryptography-driven buying, but none of these spikes came before its event.

**The run-up before the 7 October warning**, from `cm_dest_scores.csv`:

| Day | QRL move beyond the market | 1-day score | 14-day score | Volume score |
|---|---|---|---|---|
| 28 Sep | +4.5% | 1.39 | −0.02 | −0.49 |
| 29 Sep | −5.3% | −1.34 | −0.52 | −0.68 |
| 30 Sep | −1.0% | −0.09 | −0.47 | −0.93 |
| **1 Oct** | **+14.6%** | **3.93** | 0.91 | 1.30 |
| **2 Oct** | **+11.7%** | **3.22** | 2.27 | 1.52 |
| 3 Oct | +5.1% | 1.53 | 2.51 | 0.50 |
| 4 Oct | −1.6% | −0.31 | 2.29 | 0.05 |
| 5 Oct | −2.8% | −0.63 | 2.23 | −0.51 |
| 6 Oct | +5.6% | 1.61 | **3.30** | 0.94 |
| 7 Oct *(warning)* | +36.1% | 8.49 | 5.36 | 2.68 |
| 8 Oct | +9.2% | 2.50 | 6.37 | 3.48 |

**How often does QRL do this?** Over 244 scored days:

- **Four days had a one-day score of 3 or more:** 31 March, 1 October, 2 October and 7 October. Only 1–2 October lack a public trigger.
- **There was one back-to-back pair of such days:** 1–2 October.
- **The 14-day score passed 3.3 once:** on 6 October, the day before the warning.

**No public trigger was found for 1 October.**

- Starknet's rally on its quantum-resistance plans came later: its CEO's post was on 8 October and StarkWare's confirmation on 10 October, according to the timestamps in their post IDs.
- QRL's own updates reported only audit progress.

### Was it only QRL?

To test whether this was one buyer or the whole sector, Quantus (QTC) and Cellframe (CELL) were added to the destination watch. Each coin's move beyond the market, from the run with data to 29 November (1-day score in brackets):

| Day | QRL | ABEL | QTC* | CELL |
|---|---|---|---|---|
| 28 Sep | +4.5% (1.4) | +3.2% (1.7) | +103.0% | +0.0% (0.2) |
| 29 Sep | −5.3% (−1.3) | −2.4% (−1.1) | +26.2% | +1.4% (0.5) |
| 30 Sep | −1.0% (−0.1) | +5.7% (2.8) | −3.0% | +0.8% (0.4) |
| **1 Oct** | **+14.6% (3.9)** | −0.9% (−0.3) | **+31.6%** | +1.4% (0.5) |
| **2 Oct** | **+11.7% (3.2)** | **+18.9% (8.2)** | **+77.6%** | **+19.2% (4.6)** |
| 3 Oct | +5.1% (1.5) | −9.1% (−4.3) | −22.9% | +4.5% (1.3) |
| 4 Oct | −1.6% (−0.3) | −4.0% (−1.7) | −21.6% | +5.5% (1.5) |
| 5 Oct | −2.8% (−0.6) | −4.8% (−2.1) | −18.5% | −16.8% (−4.4) |
| 6 Oct | +5.6% (1.6) | +3.4% (1.7) | +11.1% | −2.7% (−0.5) |
| 7 Oct *(warning)* | +36.1% (8.5) | +15.9% (6.9) | +34.4% | +8.1% (2.1) |

\* QTC has too little history for a market-sensitivity estimate or a score, so its figures are crude (coin minus the market median). Mochimo has data only from 22 October.

- **2 October was a sector-wide day.** Every destination coin with data rose sharply beyond the market. Abelian's 8.2 would have been flagged if its volume had risen, but trading that day was only about US$34,000.
- **Quantus moved first and most.** It rose about 460% from the 27 September close to the 2 October close, with daily volume up from about US$50,000 to US$1.9 million. Its run started before its 30 September update saying NEAR Intents access was "coming very soon". It was then a three-week-old coin on one small exchange, with a normal daily swing of about 10%. A single wallet held about 73% of circulating supply on 5 October. Pre-listing speculation in a coin like that is common, so its move is weak evidence on its own.
- **Abelian and Cellframe gave their gains back within days, but QRL did not.**
- **Data caveat:** Cellframe's reported volume fell about tenfold in November, probably because a market dropped out of CoinGecko's data. Its volume scores now sit far below normal, so the monitor will rarely flag Cellframe until its baseline catches up.

Under the test set out in Next steps, a sector-wide move points to early positioning across the sector rather than one buyer. But several coins jumping on the same day also fits a shared public trigger, such as a post, a list of "quantum-safe coins", or Quantus's own listing news (see the next section).

### What was public before the warning

A search of crypto, AI and quantum news from 8 September to 7 October 2026 (30 November) found no news about QRL or the other destination coins on 1 or 2 October. But the ideas behind Drake's warning were already public, and two events land right at the start of the run-up:

| Date | Public event |
|---|---|
| 8 Sep | IonQ estimates a 20,000-qubit machine could break secp256k1 in under 26 days. OpenAI claims a Navier–Stokes solution. |
| 21–23 Sep | OpenAI says an internal model has resolved more than 100 open problems, and sets up a mathematicians' advisory group to coordinate a large coming release. |
| 23 Sep | The EU financial regulators' (EBA, ESMA, EIOPA) autumn risk report names quantum attacks on elliptic-curve cryptography as a market threat. |
| 23–27 Sep | Quant (QNT, unrelated to quantum computing) rises fivefold on banking news. Name confusion with Quantus is possible but unproven. |
| **27 Sep (Sun)** | **Vitalik Buterin's essay "The cryptographic world computer"**: Hegotá (2027) is likely Ethereum's last "normal" fork, and quantum-safe cryptography comes after. Widely covered on 27–28 Sep. |
| **27–29 Sep** | **Quantus starts its run** on its only exchange, SafeTrade. Volume goes from about US$51,000 a day to about US$1 million. No project news found. |
| 30 Sep | Quantus update: NEAR Intents access "coming very soon". |
| 1 Oct | QRL +14.6% beyond the market. No QRL announcement, and its weekly notes cover only audit progress. |
| 2 Oct | All destination coins jump. The wider market rose ahead of the US jobs report, but these figures are already adjusted for the market. Quantus appeared on CoinGecko's trending list in early October (exact date not found). |
| 6 Oct | Quantus trades on NEAR Intents. OpenAI publishes 722 AI-written maths manuscripts (6 pm EDT). |
| 7 Oct | Drake's "bunker mode" post (14:14 UTC), citing the OpenAI results. Buterin's follow-up post (23:28 UTC) is credited with helping QRL "catch the bid". |

Post times are decoded from X post IDs. The method gives Drake's post as 14:14 UTC, which matches the reported time.

**What this means for the hypothesis.** The run-up happened before the *warning*, but not before the *ideas*. By late September it was public that an AI model was solving long-standing problems and that a large release was coming. EU regulators had just flagged elliptic-curve risk, and Ethereum's co-founder had just put quantum-safe cryptography on Ethereum's roadmap. A reader could have drawn Drake's conclusion on their own before 7 October, and the destination-coin run started the day Buterin's essay appeared. Quantus's run, which led the sector, has ordinary explanations of its own: a thin market on one exchange, a NEAR listing expected soon, possible confusion with QNT, and attention from appearing on CoinGecko's trending list.

**Revised reading:** early October was most likely a narrative trade that started with public news on 27 September and fed on Quantus's momentum. It was probably not quiet insider positioning. Advance knowledge isn't ruled out, especially for QRL's 1 October jump, which still has no specific trigger. But public explanations now account for the timing, so this episode is no longer good evidence for the hypothesis. **Update (8 December):** the New York Times reports that Anthropic found the elliptic-curve weakness in October, date not given, so this episode may fall inside the private window (see "The private window, October to 1 December").

### Interpretation

QRL's normal pattern is to jump on public quantum news and then settle. Early October is the one exception in the data: a week of buying, with no news behind it, that started six days before the most prominent public warning that AI could break elliptic curves. The other destination coins show the same thing. Quantus rose from 27 September, and all of them jumped on 2 October. That matches the hypothesis, and it argues against a single buyer of QRL.

It is **not** proof, and the public timeline above weakens it further:

- **Hindsight:** the period was examined because a big event followed it, and run-ups before widely discussed news are common.
- **Short history:** 244 days, all during a year of rising quantum concern.
- **Small amounts:** trading volume barely rose, so a few speculators could explain the move.
- **Unknown cause:** the buyers could have had real inside knowledge, or seen Drake's argument forming before it went viral, or drawn conclusions from Anthropic's July post, or simply been speculating.
- **Same-day moves suggest a shared trigger:** several coins jumping on the same day fits a public post or sector call as well as quiet insiders.
- **No confirmed break:** even informed buying would show only that someone took the risk seriously, not that a break exists.

### November 2026: the "AI lab broke cryptography" rumours

This is the scenario the project was built for: public claims that people inside AI labs know of a cryptanalysis breakthrough. Checked on 30 November, with data to 29 November.

**What was said.** Galaxy Digital's head of research, Alex Thorn, traced how the rumour spread on X:

| Date | Claim |
|---|---|
| 6 Nov | **Google DeepMind** (Pushmeet Kohli's post "Advancing the frontier of cryptanalysis") reports that AI agents under human supervision found two weaknesses in legacy **RSA-1024**. One is a signature-forgery method about 1,600× better than the previous best in theory (3.5× less CPU time measured on a solved benchmark key). The other cuts batch-factoring cost by about 30× per key. The work was led by Dj Dvijotham and Abhradeep Thakurta, with Nadia Heninger and Emmanuel Thomé. DeepMind says 2048-bit keys are unaffected. |
| 14 Nov, 21:07 EST (15 Nov, 02:07 UTC) | The repository for the **Lattice Frontier Workshop** website (github.com/zkpstandard/latticefrontier, published at latticefrontier.org) is created. It's an invitation-only MIT CSAIL workshop on 16–17 Nov, co-organized by ZKProof.org. |
| 15 Nov | @stillibr says he heard a frontier AI lab had cracked ECDSA, offered as a reason for falling crypto prices. |
| 16 Nov, 15:20 UTC | During the workshop's first morning, organizer Giacomo Fenzi changes the Day 2 noon panel from "To be announced" to **"Understanding the Anthropic results"** in the public repository. Day 1 had already included a panel on "Public Perception and Responsible (Non)Disclosure" with two NIST post-quantum specialists (Ray Perlner, Yi-Kai Liu). |
| 17 Nov, 12:00 EST | The "Understanding the Anthropic results" panel takes place. |
| 20 Nov | Anthony Leverrier asks whether Anthropic has found an attack on Ring-LWE (lattice cryptography). |
| 21 Nov | @xenoimpulse relays a friend's report that lab insiders hinted a polynomial-time factoring algorithm was close. |
| 24 Nov | In a blog comment, Aaronson says he has heard "many, many rumors" that one or two labs have factoring in P. He later strikes the comment. Another X account claims a lab privately proved P=NP, with no named witness. |
| 25 Nov, 10:11 UTC | **Google Research** commits six AI-written maths papers from its **Cogentic** system (Gemini 4) to the public google-research repository. The headline claim is the first *unconditional* proof that factoring takes L_N[1/3] time; the previous proven bound was L_N[1/2] (Lenstra–Pomerance, 1992). Another paper covers discrete logarithms in small-characteristic finite fields, not elliptic curves. None has been peer reviewed, and the promised Lean proofs aren't public yet. At 2048 bits the proven bound (about 2^6400) is far worse than practical attacks (about 2^117), so nothing deployed is affected. |
| 25 Nov | Aaronson's post "HOLY SHIT ×4" says he is "virtually certain, from multiple reliable sources" that the labs hold "one or more bombshells" in cryptanalysis. He is much less sure what they are, and he doesn't have the ECDSA information people want. |
| 27 Nov | Aaronson's post "Every call", a satirical dialogue: his *specific* information is about a coming theoretical cryptanalysis result that "will not lead to imminent danger for any currently deployed cryptosystems". He says the more alarming versions are unverified. |
| 28 Nov | The Guardian covers the rumours. No lab has announced a break, and neither Anthropic nor OpenAI had commented in the coverage found. Coinbase says it sees no "immediate and practical threat" to the cryptography modern systems rely on. |
| 28–29 Nov | **The Cryptography Incident Review Group (CIRG)** appears at cirg.org: 21 cryptographers, serving in a personal capacity, who "advise on how to disclose a break, communicate with those affected, and plan for cryptographic resilience". Its only statement is listed as "forthcoming". |
| 29 Nov, 08:29 UTC | Anthropic engineer Steve Weis posts the CIRG link with no comment, and the post goes viral. At 16:25 UTC he clarifies that CIRG is independent of Anthropic and that his post wasn't an announcement. (Times decoded from the X post IDs.) |
| 29 Nov, 15:33 UTC | Fenzi renames the workshop panel from "Understanding the Anthropic results" to "Discussion" (commit fc671dd). That's seven hours after Weis's post and four hours before Curran's. |
| 29 Nov, 19:49 UTC | AI commentator Andrew Curran posts that Anthropic presented a theoretical cryptanalysis result at the workshop, and points out the overlap with CIRG (about 1.7 million views). |
| 30 Nov, 01:45 UTC | Charles Hoskinson (Cardano founder), saying he had been briefed, posts a SHA-256 hash committing to the paper's title. Cryptographer Nadim Kobeissi later posts a SHA3-256 hash of the same title and says the result is significant but doesn't affect RSA, Bitcoin or Ethereum. |
| 30 Nov, 12:10 UTC | Michael Debono (OtterSec) posts the title, found by guessing candidates with AI help: **"Quasi-polynomial quantum algorithms for integral lattices and module lattices of small rank over power-of-two cyclotomic rings"**. Checked here on 1 Dec: it matches both hashes (SHA-256 `cfbaf75b…f335a4`, SHA3-256 `560296b3…2aa387`). |
| 30 Nov | Reuters, citing three sources, reports that Anthropic plans an announcement on the security of *post-quantum* encryption, not RSA-2048. The Guardian reports that it affects ML-KEM and needs a quantum computer. As of 19:35 UTC the paper isn't out. |
| 30 Nov, 23:01 UTC | **Anthropic publishes** four theoretical papers on lattice cryptography, with Lean 4 proofs, on GitHub (anthropics/formal-math). The lead paper is the 283-page "Galactic quasi-polynomial quantum algorithms for integral and module lattices". Its abstract says the algorithms aren't practical for ML-KEM or ML-DSA parameter sets. |
| 30 Nov (by 00:53 UTC, 1 Dec) | **CIRG publishes its first statement**, an initial assessment of Anthropic's findings. It says the algorithm is quasi-polynomial and quantum, and targets certain module-lattice problems, including variants of Ring-LWE and Module-LWE. Against ML-KEM and ML-DSA at deployed sizes it needs "vastly more computation" than the best known attacks. Reports say it urged organisations not to slow their post-quantum migration. The exact publication time wasn't found. Polymarket's "Will the CIRG publish a statement" contracts resolved Yes at 00:53 UTC on 1 December. |
| 30 Nov | Aaronson's post "Now It Can Be Told": if correct, Ring-LWE and Module-LWE "can no longer be considered quantumly hard". The constants make it impractical, it is "not an imminent danger" to current encryption, and generic LWE is "apparently still standing". |

**What the market data shows** (moves beyond the market; BTC is its raw price change):

| Window | BTC | QRL (hash) | ABEL (lattice) | QTC (lattice) | CELL (lattice) |
|---|---|---|---|---|---|
| 1–14 Nov, before the first rumour | −17.5% | −18.0% | −40.6% | −25.9% | −23.4% |
| 15–19 Nov, ECDSA rumour | −3.0% | −7.5% | +5.8% | −6.1% | −7.6% |
| 20–24 Nov, Ring-LWE, factoring and P=NP rumours | −3.4% | −4.9% | +4.6% | −18.5% | +1.7% |
| 25–29 Nov, Aaronson and the Guardian | −0.2% | +3.9% | −0.7% | −17.1% | −6.4% |

QTC has no inflow scores yet (it needs 60 days of market-adjusted data), but its moves are market-adjusted from 10 November.

- **The rumour followed the selloff.** Bitcoin had already fallen from about US$78,000 to US$64,000 before 15 November.
- **No family exit.** Exit scores for the secp256k1 family and ETH stayed below 2.3 throughout, far below the 5.1 and 6.8 thresholds. Bitcoin's 14-day exchange-deposit score rose to about 1.5 before the first rumour and peaked at 2.9 on 23 November. That's under the 3.0 level that counts as support, and it's normal while prices fall. Withdrawals to self-custody were flat.
- **No flight to post-quantum coins.** They fell *more* than the market before the rumours and barely reacted afterwards. QRL rose only 3.9% beyond the market after Aaronson's post, against 36% on the day of Drake's October warning. Possible reasons: broad risk-off selling; rumours that included P=NP and lattice attacks, which would leave no safe destination; or the rumours simply weren't believed.
- **No consistent discount on lattice coins after the Ring-LWE rumour.** QTC fell, but it was already falling after its October listing peak, and Abelian, which is also lattice-based, rose.

**The Google results.** Neither Google result touches elliptic curves or lattices, and blockchains don't use RSA, so no market effect was expected. None appears in the data: on 6 and 25 November, family exit scores were below 1.4 and no destination coin showed unusual buying (all one-day inflow scores were under 1.9). Two things still matter:
- **The workshop link.** Thakurta and Heninger, who led the RSA-1024 work, both spoke at the Lattice Frontier Workshop 10 days later. Thakurta's talk was "Automated Cryptanalysis of Digital Signatures", most likely this work.
- **The rumours.** The Cogentic factoring paper gave the "factoring in P" rumours something real to grow from. Aaronson said it contained "some big theoretical results" but "nothing of practical relevance for cryptography".

So by late November, at least two labs (Google and Anthropic) had AI cryptanalysis results either published or briefed to experts. Google published its results openly. Anthropic's were shown at a closed workshop.

**The Lattice Frontier Workshop.** The programme, checked in the public repository on 30 November:
- **Day 1, lattice and AI cryptanalysis:** "Probing Lattices with AI Models" (Peikert), "How to Measure Progress in Lattice Cryptanalysis" (May), "Lattice Hardness Estimators" (Nguyen), and "Automated Cryptanalysis of Digital Signatures" (Thakurta, Google DeepMind).
- **Day 1, disclosure:** a panel on "Public Perception and Responsible (Non)Disclosure", with two NIST post-quantum specialists.
- **Day 2:** "A Selection of Lattice Targets" (Fenzi), "Quantum Algorithms for Lattices" (Boneh), "AI for Code-Based Cryptanalysis" (Jain), the renamed panel, and "Cryptography via Publicly Available Models" (Vaikuntanathan).
- **Overlap with CIRG:** all 14 academic organizers, hosts and speakers are CIRG members. The three speakers who aren't are from Google DeepMind and NIST.

So CIRG is, in effect, the workshop's academic participants. Vaikuntanathan has reportedly called some of the rumours "blown up" and others "flat out wrong", while telling organisations to "have Plan B and Plan C ready before Plan A breaks". The place and date of those remarks weren't found.

**What this means for the hypothesis.** This is the situation the project set out to detect: a defined group, with non-public information about a cryptanalysis result from an AI lab. It includes the workshop participants, NIST staff, and presumably the lab's own researchers. The group learned of the result by 17 November, three days before the first lattice-specific rumour (20 November) and 12 days before the public link to Anthropic. The panel title itself sat on a public website from 16 November, but nobody seems to have noticed it until 29 November.

The evidence points to **lattice** cryptography, not elliptic curves. If so, the type-2 exit this monitor looks for (leaving secp256k1 or Ed25519) isn't the relevant trade. The relevant test is whether the lattice destinations (ABEL, QTC, CELL) were sold relative to hash-based QRL after 16 November. They weren't. From 15 to 19 November, ABEL rose 5.8% beyond the market, while QTC (−6.1%), CELL (−7.6%) and QRL (−7.5%) fell about equally. And neither signature family showed any exit. This is consistent with Aaronson's description of a theoretical result with no immediate danger to deployed systems. Given what the participants heard, they had no reason to sell anything.

**What the result means for this project (30 November).**
- **Elliptic curves aren't affected.** The algorithm is quantum and targets structured lattices. Any quantum computer able to run it could already break secp256k1 and Ed25519 with Shor's algorithm. So the type-2 exit this monitor looks for has no new reason to happen.
- **It hits the coins people would move to.** ML-DSA (Dilithium) and ML-KEM rest on exactly these module lattices. QTC uses ML-DSA-87, and CELL's native chain uses Dilithium among others; Abelian is lattice-based too (its exact scheme isn't checked here). Hash-based QRL and MCM are untouched. So is generic, unstructured LWE.
- **It decides an argument.** On 9 October, Hoskinson rejected Buterin's warning that AI-accelerated maths could weaken lattice cryptography. Cardano's post-quantum plans use lattices, while Ethereum's roadmap moved to hash-based signatures. Hoskinson was among those briefed before publication.
- **Insider test, so far:** no sign of anyone acting before the news.
  - From 15 to 19 November (workshop to first lattice rumour), lattice coins weren't sold relative to QRL (see above).
  - ADA didn't lag ETH: relative to the market median, ADA−ETH was −2.8 points (1–14 Nov), +3.8 (15–19 Nov) and +0.7 (20–29 Nov). Those are simple market-adjusted returns.
- **Public-reaction test (30 November, from the 1 December run).** The market reacted to the leak, not to the publication, and only by buying the hash-based coin.
  - **QRL rose 34.7% beyond the market** (one-day score 7.6, volume score 2.7). Volume went from about US$33,000 to US$247,000, and it was flagged as an inflow episode. The UTC day closed an hour after Anthropic's 23:01 UTC announcement, so nearly all of the move followed the title leak (Hoskinson's hash at 01:45 UTC, Debono's reveal at 12:10 UTC), Reuters and Aaronson's post.
  - **The lattice coins weren't sold:** ABEL +0.2%, QTC −5.5%, CELL +6.4%, MCM −1.3% (crude). Buyers moved into the hash-based coin without leaving the lattice ones.
  - **No family exit:** secp256k1 one-day exit score 1.1 and ETH 0.6, as expected for a result that doesn't touch elliptic curves.
  - **No Cardano penalty:** ADA was +0.4% beyond the market and ETH −1.2%.
  - **Interpretation:** this is the same pattern as 31 March and 7 October. QRL jumps on public quantum news. This time the news was about lattices, and hash-based QRL was the only coin to gain.
  - The publication date (30 November) was added to `events.csv` on 1 December with scope `dest`. It labels destination-coin episodes only and doesn't hide exits from the elliptic-curve families, which the result doesn't affect.

**About CIRG.** The group says nothing about what prompted it, and it names no incident. Its membership leans heavily toward lattice cryptography: Lyubashevsky (a co-designer of ML-DSA/Dilithium), Peikert, Micciancio, Vaikuntanathan, Nguyen, Stephens-Davidowitz and Aggarwal, plus Jain and Lin, who build on lattice assumptions. It also includes factoring and RSA experts (Heninger, May, Tromer), proof-system researchers (Chiesa, Fenzi, Thaler), and Boneh, Green, Kalai, Tessaro, Rouach and Ryan Williams. A body set up to manage a disclosure, staffed largely by lattice experts, fits Aaronson's "theoretical cryptanalysis result" being about lattice problems. The workshop programme above now supports this reading, though nothing has been announced. If that's right, it would matter to this project more than an ECDSA break would. Three of the five destination coins (ABEL, QTC, CELL) depend on lattice problems, and so does the post-quantum migration many chains are planning. A ready-made group for handling a disclosure also suggests the announcement isn't far off. **Update (1 December):** this reading was right. CIRG's first statement, published on 30 November alongside Anthropic's papers, assesses the lattice result (see the timeline).

**Monitor implication.** CIRG's first statement came out on 30 November, the same day as Anthropic's papers, so the existing 30 November entry in `events.csv` covers it. The lattice coins didn't lag QRL in the days before (see "Insider test, so far"). With prices for both hash-based and lattice-based coins, the destination watch can tell a lattice break from an elliptic-curve break.

**Interpretation.** If any lab insiders acted on non-public results, they did it in amounts too small for this monitor, or through silent routes (cash, stablecoins, private OTC trades). That fits Aaronson's 27 November account: the result he has specific information about is theoretical, which would give insiders no reason to exit. The monitor can rule out a large, broad exit before or during the rumours, and nothing more.

### Prediction markets

**The idea.** People who know of a coming cryptanalysis result could bet on it on Polymarket or Kalshi. Those markets are tiny, so a single informed trader would stand out far more than in crypto prices. Checked on 1 December, from the platforms' free public APIs.

**The catch: insiders need a contract that pays out on their secret.** Before 30 November, the main cryptography markets were:

| Market | Pays out if | Size | Pays out on Anthropic's result? |
|---|---|---|---|
| Polymarket, "Quantum breaks Bitcoin by…" (2026 and 2027) | A quantum computer derives the key of an exposed Bitcoin address, proven on-chain | about US$4,700 traded; the 2026 contract shows no price points after 6 Oct | No |
| Kalshi, "first useful quantum computer" (KXQUANTUM) | A quantum computer breaks RSA-2048 with Shor's algorithm, or simulates certain enzymes | about 21,000 contracts traded on the before-2027 contract | No |
| Polymarket, "Will Satoshi move any Bitcoin in 2026?"; Kalshi, "…by 2027?" | Any wallet Arkham labels as Satoshi's sends coins | about US$6.3M and 1.5 million contracts traded | No (but it is the market an elliptic-curve break would hit first) |
| Kalshi, "polynomial-time classical factoring algorithm" and "RSA-1024 factored" (created 22 Nov, 03:04 UTC); "RSA-2048 factored" (26 Nov, 02:52 UTC) | A classical factoring breakthrough, or the RSA challenge numbers are factored | from nothing to about 19,000 contracts traded in each by 1 Dec | No |
| Polymarket, "Will RSA-2048 be factored by…?" | RSA-2048 is factored | about US$840 by the evening of 30 Nov; about US$400,000 across four contracts by 11:27 UTC on 1 Dec | No. **Created 30 Nov, 03:22 UTC**, after the leak began |

A theoretical quantum attack on lattices pays out on none of them. So for this result, prediction markets had nothing for an insider to trade. The factoring and RSA markets were bets on the louder, wrong rumours, and Polymarket's RSA-2048 market opened 1.5 hours after Hoskinson's title hash (01:45 UTC). Markets get created in response to rumours, so the relevant contract tends to appear only after the secret has started to leak.

**What the prices showed anyway** (Polymarket price history, UTC):

- **RSA-2048 by 31 Dec 2026 (hourly, 30 Nov).** Yes opened at 3.6%, rose to 14.4% at 06:00 and fell to 4.1% by 09:00. That was three hours before Debono published the title (12:10). It ended at 1.6% at 21:00, after Reuters. The drop before the title was public is the only pattern here that looks like informed selling, though Kobeissi's "not RSA" post may explain it (its time wasn't checked). With about US$600 traded, one person could account for the whole move.
- **"Will Satoshi move any Bitcoin in 2026?" (daily).** Yes was 3.0–3.3% from late September through October, including 3.15% on 7 October, the day of Drake's warning. It drifted from 2.8% on 1 November to 2.0–2.4% through the rumours, and was 1.65% on 1 December. Its high for the year was 11.85% on 6 February, the day after the crash. Traders priced no rising chance that Satoshi's exposed-key coins would move.
- **A second Anthropic secret: the Riemann hypothesis proof.** Anthropic mathematician Levent Alpöge announced a Lean-checked, Claude-assisted proof on 20 November. People inside Anthropic presumably knew of it beforehand. At 12-hourly resolution there was no drift beforehand:
  - "Anthropic announces a Millennium Prize solution by Dec 31": 8.5–9.0% from 10 to 17 November, 6.3–7.6% from 18 to 20 November, then 77.3% at 00:00 on 21 November. A single 2.6% print at 12:00 on 17 November is probably a thin order book.
  - "AI solves the Riemann Hypothesis in 2026": 6.5% from 14 November to 12:00 on 20 November, then 77% at 00:00 on 21 November.
  - Unexplained: the Anthropic market rose from 8.5% on 26 October to 21.5% on 30 October, then fell back. No cause found yet.
- **"AI solves P versus NP in 2026":** about 4.5–5.5% until 23 November, then 11.9% at 00:00 on 24 November and 14.7% on 26 November. That is around the 24–25 November "factoring in P" and "P=NP" rumours and Aaronson's posts, but the order hasn't been checked against post times.
- **Kalshi KXQUANTUM before 2027:** seven trades of up to 97 contracts each in November, at 1¢ or less (US$1 or less a trade), with nothing unusual.

**Market creation against the rumour timeline.** First full run of `pm_discover.py` (with `--backfill`), 1 December, 11:27 UTC. Creation times of new events on these topics, from 15 November:

| Public rumour or event (UTC) | New markets that followed (UTC) |
|---|---|
| 15 Nov: "a lab cracked ECDSA" (@stillibr) | None. No elliptic-curve market had been created since June; the first came on 3 Dec (see "December 2026"). |
| 16–17 Nov: Lattice Frontier Workshop (closed) | None on cryptography. Kalshi opened "Will Google announce a Millennium Prize solution?" at 01:02 on 17 Nov, after the workshop's first day, probably extending its existing OpenAI and Anthropic series. |
| 20 Nov: Alpöge's Riemann hypothesis claim | Polymarket, "Alpöge's Lean proof independently verified in 2026?" (19:57, 20 Nov) |
| 20 Nov: Leverrier asks about an attack on Ring-LWE | None. **No lattice market was created until 3 Dec** ("Will ML-KEM be broken by…?", 20:02 UTC), three days after the 30 Nov publication. |
| 21 Nov: insiders hint that polynomial-time factoring is close (@xenoimpulse) | Kalshi, "polynomial-time classical factoring algorithm" and "RSA-1024 factored" (03:04, 22 Nov) |
| 24 Nov: Aaronson's "factoring in P" comment; P=NP claim | Kalshi, "AI lab solves another Millennium Prize Problem" and "which Millennium Prize Problem next" (17:27–17:29, 24 Nov); "Alpöge retracts" (05:30, 25 Nov); "RSA-2048 factored" (02:52, 26 Nov); "how will P vs NP be resolved" (06:39, 26 Nov) |
| 30 Nov: title hashes (01:45), title reveal (12:10), Reuters | Polymarket, "RSA-2048 factored" (03:22); "RSA-1024 factored" (16:50); P vs NP and Millennium Prize series (20:43–20:53); "CIRG announces RSA-2048 factored" and "CIRG publishes a statement" (20:56–20:57) |
| 30 Nov, 23:01: Anthropic publishes | Polymarket, "polynomial-time classical factoring algorithm" (01:18, 1 Dec) |

- **Every new market followed a public rumour,** usually within hours to a day. None came before the rumour it bet on.
- **Market creators bet on the loud rumours** (factoring, RSA, P vs NP), which turned out to be wrong. Nobody opened a market on lattices, which the result was actually about, until 3 December. New markets measure what the public believes, not what insiders know.
- **The tool flags these as bursts:** maths markets in the weeks of 23 and 30 November, and RSA markets in the week of 30 November. Each topic had a median of zero new events a week over the previous 26 weeks.
- **After the publication, the money went to the losing side of the rumours.** By 11:27 UTC on 1 December, Polymarket's four RSA-2048 contracts had traded about US$400,000, most of it in the previous 24 hours. Yes for "factored by 31 Dec 2026" stood at 1.9%. Kalshi's factoring and RSA contracts fell 12–39 points in a day. The Kalshi Satoshi market traded 56,800 contracts in 24 hours, against about 3,600 on a usual day, while its Yes price fell a point to 2.0%. That is consistent with traders unwinding bets that elliptic curves or RSA had been broken.

So far this matches the coin data: no sign that anyone acted before the news.

**Why prediction markets are a weak insider detector:**
- **Missing contracts.** An insider can only bet if a market pays out on their secret. Few do, and new ones arrive with the rumour.
- **Tiny stakes, high risk.** The cryptography markets hold hundreds to a few thousand dollars. Both platforms run insider-trading surveillance, so a lab employee would risk a lot to win a little.
- **Bigger money goes elsewhere.** Anthropic has been listed since November (ANT). Trading on its research news would be a securities matter, outside this project.
- **Wallet-level tracking is excluded.** Published insider detection on Polymarket follows individual wallets (fresh accounts, funding sources). This project uses aggregate data only.

**What is still useful: new markets as a rumour signal.** Opening a market on a niche topic such as "RSA-2048 factored" shows that a rumour is spreading, even if the market never trades. `pm_discover.py` turns this into a daily check:
1. **New markets.** It searches Polymarket and lists open Kalshi events for six topics: elliptic curves (including Satoshi's coins), RSA and factoring, lattices and post-quantum cryptography, quantum computers, cryptography in general, and AI-proved maths. It logs each matching market with its creation time and the nearest event in `events.csv`.
2. **Bursts.** For each topic, it counts new events per week and flags a week with at least three, and more than three times the topic's median week over the previous 26 weeks.
3. **Attention.** It flags open markets whose 24-hour volume is at least five times their usual day (and at least US$1,000, or 1,000 contracts on Kalshi), or whose price moved 10 points or more in a day. Once daily snapshots build up, it also compares volume with each market's own history.
4. **Watchlist.** It shows the three largest open markets in each topic, such as the Satoshi market.

It reads only market listings (titles, dates, prices, volumes). It never fetches trades or account data, and it doesn't store the creator address Polymarket includes in listings.

```
python3 pm_discover.py --backfill --events events.csv   # first run: also fetch closed Polymarket markets
python3 pm_discover.py --events events.csv              # daily
python3 pm_discover.py --offline --now 2026-11-30       # new markets and bursts as of a past day
```

It prints a short brief (added 19 December), also written to `pm_report.txt`: new markets since the previous download, one line per event; a watchlist of key markets from `pm_watchlist.csv` with the change since the previous download (markets with under US$100, or 100 Kalshi contracts, traded in 24 hours are marked thin); the busiest attention markets with at least US$5,000, or 5,000 Kalshi contracts, traded; and any burst this week. Since 21 December it adds two sections after each download:
- **Timing:** the minute each big move began (watchlist and attention markets that moved 10 points or more). It uses Kalshi's anonymous trade feed and Polymarket's minute prices, and warns when a thin book left a misleading last price.
- **Repositories:** new pushes, branches, pull requests and commits, with times, in AI labs' public maths repositories (`pm_repos.csv`).

`--timeline KEY --from TIME --to TIME` prints one market minute by minute. The full report goes to `pm_report_full.txt` (`--full` prints it). It also writes `pm_markets.csv`, and caches `pm_data/`. It was tested on mocked API responses with planted new markets and spikes, then run live twice on 1 December (results above).
- **First run (11:27 UTC):** it found 170 markets, 17 of which were false matches, such as sports listings that use "RSA" for South Africa, a company called AES, and earnings-call "mention" markets. Its Polymarket topic listings failed with HTTP 406.
- **Fixes:** the topic patterns were tightened, and markets already in the cache are re-checked against them on every run. Requests that get a 406 are retried with different headers.
- **Second run (11:36 UTC):** the topic listings worked, and 867 Polymarket events were checked, against 453. It found 156 markets in 50 events, with no false matches. It added Polymarket's "polynomial-time classical factoring algorithm" market (created 01:18 UTC, 1 Dec), which the first run had missed.
- **Network failures (2 December):** a run in which Polymarket couldn't be reached (DNS errors) produced a report that showed the previous day's Polymarket figures without saying so. The script now stops a platform's requests after three network failures in a row, shows each platform's download status at the top of the report, marks markets not refreshed by the last download as [old], leaves them out of the attention section, and exits with status 2.
- **False match (19 December):** two chess-tournament markets matched the AI-maths topic because a player is named Erdős. The pattern now requires "Erdős problem" or "Erdős conjecture", and the two markets were dropped from the cache.

### December 2026: the US statement, the dormant-coin moves and the labs' confirmation

Checked on 3 December; timeline corrected and 3–4 December data added on 5 December. Prediction-market data to 01:11 UTC on 5 December (daily `pm_discover.py` runs and Polymarket's hourly prices). Coin data to 4 December (5 December runs; Bitcoin's and Ethereum's 4 December exchange flows from the 09:38 UTC run). 5 December added on 6 December. 6–7 December and the New York Times report added on 8 December. 8–10 December and the congressional briefings added on 11 December. 10–12 December and Upbit's cold-wallet migration added on 12 December. 12–16 December and Zhang's paper added on 17 December. 16–18 December and the exchange migrations added on 19 December; 18–19 December added later that day: coin data to 18 December, prediction-market data to 11:30 UTC on 19 December. 19–21 December and OpenAI's Birch and Swinnerton-Dyer claim added on 21 December: coin data to 19 December, prediction-market data to 22:08 UTC on 20 December, with minute-level market prices and GitHub times read on 21 December. 20–24 December added on 25 December: coin data to 23 December (24 December had prices for only 6 of 19 coins), prediction-market data to 00:13 UTC on 25 December. 24–26 December added on 26 December: coin data to 25 December, prediction-market data to 11:33 UTC on 26 December. 26–28 December added on 28 December: coin data to 27 December, prediction-market data to 11:11 UTC on 28 December. 28–31 December added on 31 December: coin data to 30 December, prediction-market data to 07:36 UTC on 31 December.

**What happened (UTC):**

| Date | Event |
|---|---|
| 1 Dec | Fireblocks researcher Oren Yomtov publishes a white paper on Post-Quantum Bitcoin (PQB). |
| 2 Dec, by 15:52 | The NSA releases "NSA Advises Immediate Transition to Post-Quantum Cryptography to Protect National Security Systems". Its inventory step lists algorithms outside CNSA 2.0 or 1.0, including elliptic curves other than P-384 and P-521, and EdDSA. It sets no new deadlines. |
| 2 Dec, by 16:02 | **Joint statement by the NSA, CISA and the White House Office of the National Cyber Director.** It says US companies building what it calls "Super Intelligence (SI)" models have told the government about discoveries affecting the security of some cryptography in use today. It says they "do not present an immediate and widespread threat". It names no company, discovery or algorithm, and doesn't mention quantum computers. None of the three documents mentions Anthropic, Bitcoin or Ethereum. |
| 3 Dec, 03:19 (late on 2 Dec, US time) | Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle issue a joint statement backing the government's guidance and urging organisations to adopt NIST's post-quantum standards and "accelerate the migration as soon as possible". It doesn't say which companies made disclosures. |
| 3 Dec, 03:25 | Cloudflare CEO Matthew Prince on X: "Yes, we were briefed on something. Yes, it's a big deal." |
| 3 Dec, 03:41 | Prince, replying in the same thread: "Assume anything that uses RSA or Elliptic Curve cryptography." |
| **3 Dec, 04:25** | **The first dormant coins move.** A 50 BTC block reward from December 2009, held in a pay-to-public-key output, is broadcast at 04:25 UTC (first received by blockchain.com's node; mined at 04:27 in block 978,573), going to a single new P2WSH address that hides its key. That's about an hour after the companies' statement and Prince's post, and about 12.5 hours after the government releases. More followed through the day, with Whale Alert alerts from 05:50: reports count at least 13 such 50 BTC rewards from 2009–2010 and a 799 BTC wallet dormant for 10.7 years. None is linked to Satoshi Nakamoto. |
| 3 Dec (time not found) | Prince, asked whether RSA-2048 had been cracked: "There are things worse than that." Bitcoin fell about 7% over the following hours. |
| 3 Dec | Blockstream CEO Adam Back says the advisory's list of elliptic curves outside CNSA 2.0 (which includes secp256k1) dates from October 2016, so it isn't new evidence against Bitcoin's curve. |
| 2–3 Dec | Cryptographer Filippo Valsorda concludes that 256-bit elliptic curves (P-256, Curve25519, X25519, Ed25519) are likely broken or much weaker than thought, probably by a classical attack. He reads "immediate and widespread" as meaning the attack may be barely practical. **This is his inference: no lab has confirmed an elliptic-curve result.** |
| 3 Dec (time not found) | Crypto Times reports that a 2009 miner moved 300 BTC out of P2PK outputs to hashed addresses. Whether this overlaps with the coins above wasn't checked. |
| 3 Dec | Bitcoin traded at about US$56,400–57,200 during the transfers. CoinDesk's ticker later showed about US$52,960, down about 11.7% on the day. |
| 3 Dec (time not found) | The UK National Cyber Security Centre's chief technology officer tells journalists the discovery is new and valid, and separate from Anthropic's lattice papers (as summarised by Café Security Research). |
| 3 Dec (time not found) | Ten Bitcoin developers say they intend to draft proposals by the end of January 2027 for transacting on Bitcoin without relying solely on elliptic-curve cryptography. |
| 3 Dec, 14:43–21:28 | New prediction markets open, the first since 1 December: what the briefing Cloudflare's CEO described was and who found it (15:24–15:25), whether secp256k1 will be broken (18:00), whether ML-KEM will be broken (20:02), and others (see "Prediction markets, 3–5 December"). |
| 4 Dec, by 02:47 | Bruce Schneier's post "NSA Urging Rapid Transition to Post-Quantum Cryptography" (dated 3 Dec, 7:25 AM, timezone not shown; first Hacker News submission at 02:47 UTC on 4 Dec) reads the NSA guidance as pointing at 256-bit elliptic curves such as P-256, not RSA, and not as a quantum break. He calls the panic unwarranted but the matter real. A first update says OpenAI told its researchers to stop cryptography work. The post doesn't mention cryptocurrency. |
| 4 Dec, by 21:25 | Schneier updates the post: a source told him P-256 was broken, though he doesn't know the details (Hacker News submission titled with that claim at 21:25 UTC). The first public claim found that names a specific curve. |
| 4 Dec | Bitcoin falls below US$45,000, reportedly touching about US$42,000 on Binance, and Ethereum below US$1,400. Coverage cites quantum fears, an AI-stock sell-off and a weaker-than-expected US jobs report for November. Coin Metrics daily closes: BTC US$45,168 (−14.8%), ETH US$1,414 (−12.6%). |
| 4 Dec, 22:32–23:10 | Bitcoin's after-hours fall, from Coin Metrics' minute prices: flat near US$48,000 from 20:00 to 22:30 UTC, then −11.4% in 38 minutes to about US$42,700. That is about an hour after Schneier's P-256 update reached Hacker News; the same day's coverage also cites a Trump Media margin call, so the trigger is unclear. |
| 5 Dec, 10:28 | A wallet that Arkham had tagged "Satoshi Nakamoto" broadcasts a move of 50 BTC from a December 2009 block reward to a new bech32 address. Arkham then says an early miner moved the coins, not Satoshi, and the label is withdrawn (time not found). |
| 5 Dec, 13:55 | Statistician John D. Cook speculates, from unverified rumours, that the security of a 256-bit elliptic-curve key falls from 128 to about 85 bits. He names no specific curve. |
| **5 Dec, 17:22** | **Joint statement by Anthropic and OpenAI** (first Hacker News submission). Researchers at each company separately found weaknesses in cryptography in use today, using unreleased models, and reported them to the US government, which "referred to these discoveries in its December 2 announcement". The findings are unrelated to Anthropic's lattice papers; NIST's post-quantum standards are unaffected; no algorithm, method or discovery date is given. |
| 5–6 Dec (time not found) | The Wall Street Journal reports that cryptographers believe the weakness concerns P-256 (NIST's secp256r1), not secp256k1 or Ed25519. That is their inference; the labs have named no algorithm. |
| by 5 Dec (reported 7 Dec) | Browser and operating-system makers, including Chrome, Edge and Windows, announce plans to distrust P-256 and speed up the move to post-quantum cryptography. |
| 7 Dec (US time; earliest coverage found 00:10 UTC on 8 Dec) | **The New York Times**, citing sources, reports that Anthropic found a weakness in elliptic-curve cryptography in October and OpenAI essentially replicated it in November; that the NSA asked the companies to keep the work in small teams; and, per Gizmodo's summary, that the attack doesn't need a quantum computer. Not confirmed by the labs, which have named no algorithm or date. |
| 6 Dec (time not found) | Reuters reports that the NSA is weighing restrictions on AI labs' cryptography research. The NSA hasn't said whether it has asked labs to pause or narrow such work. |
| **9 Dec (Wednesday; time not found)** | **Classified closed briefing** by OpenAI and Anthropic to the House Homeland Security Committee, requested by Democratic members James Walkinshaw and Bennie Thompson; no administration officials attended. Walkinshaw said it contained nothing inconsistent with public reporting. Members then asked CISA, NIST, ODNI and the White House cyber office for briefings, and the chairman, Andrew Garbarino, said he would welcome one from the NSA. Members of the Senate Intelligence Committee and the ranking Democrat on Senate Homeland Security said they had not yet been briefed; Mark Warner, the Intelligence Committee's incoming chairman, wants a full-committee briefing. |
| 10 Dec, by 07:40 | **Upbit**, South Korea's largest exchange, completes a migration of the Bitcoin it holds for customers to new cold-wallet addresses, which it calls a pre-emptive step for changes in the cryptographic environment (notice at 16:40 Seoul time). On-chain reports put it at about 199,000 BTC in 12 new wallets (another report says 24,000 BTC). One report says the new addresses are SegWit (P2WPKH), which keep the public key hidden until the coins are spent: a type 1 defence by an institution. Upbit also warns of scammers telling users to move coins to a "quantum safe wallet". |
| 10 Dec, 15:00 | Public hearing of the House Homeland Security cybersecurity subcommittee, "Not If, But When: Frontier AI, Encryption Risks, and America's Readiness for a Major Incident" (announced 3 Dec). No AI-lab witnesses. |
| by 11 Dec (reported) | Later reporting, summarised by Bitfinex, says the discoveries concerned elliptic-curve cryptography, with Anthropic's researchers estimating the cost of exploiting the weakness at "hundreds of millions to billions of dollars": within reach of a nation-state, not of ordinary attackers. Not confirmed by the labs. |
| 15 Dec, by 14:01 | CryptoQuant reports that Bitcoin held at addresses with visible public keys has fallen by 919,000 BTC as coins move; it calls the exposed supply an upper bound on coins at risk. Probably includes exchange migrations such as Upbit's. |
| 15 Dec, by 16:40 | Coinbase's head of cryptography warns that a feasible elliptic-curve attack would threaten Ethereum, exchanges, wallets and custody systems as well as Bitcoin. |
| 15–16 Dec (submitted 15 Dec; paper dated 16 Dec) | **Kaiyi Zhang (Tsinghua University)** publishes a classical algorithm for the elliptic-curve discrete logarithm problem, developed with OpenAI's newest model. Too slow for keys in use today: it beats the best known method only above 256 bits, and hasn't been reviewed. Matt Corallo (Bitcoin Core) calls it "a very substantial theoretical chink"; Tim Ruffing says existing methods still break 256-bit curves faster. The first public algorithm of this kind; not necessarily the labs' result. |
| 14 Dec | **Bitget** says it is moving its cold-wallet Bitcoin to fresh single-use P2WPKH and P2WSH addresses whose public keys have never been exposed, to finish by 31 Dec 2026. |
| 16 Dec, by 11:57 | **Coinbase** says it has started moving all of its Bitcoin cold storage to quantum-resistant addresses and expects large on-chain movements over the next few days. Its migration began on 4 Dec, its roadmap was published on 10 Dec, and it aims to finish by 19 Jan 2027. |
| 17 Dec, by 19:08 | **Binance** publishes a post-quantum roadmap: infrastructure upgrades by the end of January and cold-wallet migration to single-use addresses by the end of Q1 2027, plus US$10 million for other blockchains. Galaxy Research reports Binance has already moved about 340,525 BTC into eight new SegWit addresses whose public keys had never appeared on-chain (date not found; possibly part of the 10–11 Dec outflow). |

Release times are the first Hacker News submission of each (the advisory at 15:52:27 UTC, the joint statement at 16:02:38, the companies' statement from anthropic.com at 03:19:43), and X post times decoded from post IDs. nsa.gov gives no times.

**What the prediction markets did:**
- **No movement before the statement.** Polymarket's "Will Satoshi move any Bitcoin in 2026?" stayed at 1.55–2.05% through 1 and 2 December, including after the government statements. Daily `pm_discover.py` runs on 1 and 2 December also showed nothing unusual in the elliptic-curve markets.
- **It moved with the on-chain transfers.** Hourly Yes prices on 3 December: 1.65% at 05:00, 1.95% at 06:00, 2.55% at 07:00, 4.1% at 08:00 and 4.45% at 10:00. It traded US$436,200 in 24 hours, against about US$19,300 on a usual day. Kalshi's "Satoshi moves any Bitcoin by 2027" rose from 3.0% to 4.0%, on 42,000 contracts against about 3,800 on a usual day. (These markets resolve on coins labelled as Satoshi's, which the moved wallets are not.)
- **RSA rose again.** Kalshi's "RSA-2048 factored before 2028" jumped 18 points, to 38%. Polymarket's RSA-2048 contracts for 2026, March 2027 and 2027 rose 1.6–5 points, on about US$310,000 of trading in 24 hours.
- **The Bitcoin quantum upgrade rose.** "Bitcoin quantum-resistant upgrade implemented in 2026?" rose 3.9 points, to 5.9%, on US$3,500 against US$17 on a usual day.
- **No new market on elliptic curves or lattices by 11:19 UTC on 3 December.** They opened later that day (see "Prediction markets, 3–5 December").

**What this means:**
- **No sign of anyone acting early, so far.** The labs' disclosures to the government came at dates that haven't been made public, so the window of private knowledge is unknown. Within the prediction-market data, nothing moved before the 2 December statement, and the big move came only after the on-chain transfers.
- **The dormant coins followed the industry statement, not the government releases.** The first moved about an hour after the companies' statement and Prince's post, and more than 12 hours after the NSA releases. That fits owners reacting to public warnings rather than acting on advance knowledge. The on-chain record can't show when the transaction was signed, only when it was broadcast.
- **These transfers are the "type 1" defence** in "Two kinds of vulnerability": coins with exposed public keys moved to fresh hashed addresses on the same chain. As the report predicted, they can't be told apart from theft on-chain. A move into hashed P2WSH addresses looks more like owners protecting coins than a thief cashing out, but nothing proves it. They followed public warnings, so they show no advance knowledge.
- **The monitor has a blind spot for this scenario.** Its main test compares the secp256k1 family (Bitcoin and others) with the Ed25519 family (Solana, Cardano and others). If both 256-bit curve families are weakened, as Valsorda suspects, both would fall together and the comparison would cancel out. ETH (secp256k1) and XRP (either curve) would fall too. Only the destination watch (coins that use no elliptic curves) and Bitcoin's and Ethereum's exchange flows could show an exit. Bitcoin's 11.7% fall can't be separated from the wider market with the family tests. **Addressed on 3 December:** the all-curve test (section 3, step 10) now surfaces broad falls of the elliptic-curve market and checks whether the coins without elliptic curves held up.
- **Coin data for 2 December** (the US statements were public by 15:52 and 16:02 UTC):
  - **The coins without elliptic curves rose, including the lattice coins.** Quantus +37.6% beyond the market, from about US$25 to US$35 on US$1.6 million of volume, nearly three times its recent level. Abelian +6.0%, QRL +4.7% (after −15% on 1 December), Cellframe −1.7%. Quantus can't be scored until it has 60 days of market-adjusted history (about early January), and its volume score is held down by its October volumes.
  - **Reading:** buying in post-quantum coins on the day the NSA told national security systems to move to post-quantum standards. Quantus signs with ML-DSA, which is in CNSA 2.0. No project news was found. With only daily prices, it can't be shown whether the buying came after 15:52 UTC.
  - **No family exit:** all family scores were 1.3 or below.
  - **No sign of early action before 2 December** in the coin data either: no family exit, and no destination buying apart from the public reaction on 30 November.

**Coin data for 3–4 December** (5 December runs; prices at about 01:29 UTC, Bitcoin's and Ethereum's 4 December exchange flows at about 09:38 UTC):
- **3 December: Bitcoin fell alone.** It closed down 10.1% at US$52,985, while the median elliptic-curve coin fell 2.5%. Most fell 2–8%, and Zcash (+22.7%), Algorand (+18.4%) and NEAR (+10.8%) rose. Why those three rose wasn't checked; Algorand's post-quantum (Falcon) state proofs are one possibility. The secp256k1 one-day exit score was 3.6 and XRP's 4.5, below the 6.8 threshold.
- **3 December: coins moved onto exchanges.** Bitcoin exchange deposits were 98,270 BTC, against 21,728 the day before (one-day score 3.95), and withdrawals 78,004 BTC. A net 20,300 BTC moved onto exchanges (net-withdrawal score −6.3), against 4,900 the day before. That points to selling rather than holders moving coins into self-custody, though withdrawals also rose about fourfold, so liquidations and arbitrage explain part of it. Ethereum deposits scored 2.5. Bitcoin's trading volume was 5.4 times the day before.
- **3 December: every coin without elliptic curves was bought.** The basket score was 10.9, the highest in the data (the previous high was QRL's 8.5 on 7 October). Moves beyond the market:
  - QRL +48.9% (score 10.1), on about US$735,000 of volume, up from US$49,000.
  - Cellframe +156% (22.7), on US$1.7 million, up from US$35,000. That volume is real, not the November data gap.
  - Abelian +23.6% (6.1), and Mochimo about +89% (crude).
  - Quantus was flat (+0.8%, crude) after +37.6% on 2 December, on US$14 million of volume.
  - The lattice-based coins were bought as eagerly as the hash-based ones, three days after the lattice result. That fits fear about elliptic curves, and the NSA's advice to move to the lattice-based ML-KEM and ML-DSA, rather than fear about lattices.
- **4 December: the largest broad fall in the data.** Every elliptic-curve coin except Algorand (+7.5%) fell, by a median of 15.1% (Bitcoin −14.8%, Ethereum −12.6%, Polkadot −21.8%). The all-curve one-day score was 8.3; the highest earlier unexplained all-curve episode scored 6.8 (9 December 2024). The coins without elliptic curves held up (basket score 3.9, three of four up: Abelian +23.1% and Quantus +44.1% beyond the market, QRL flat, Cellframe −5.2%), and Bitcoin exchange deposits rose (one-day score 3.7), with nothing against, so the episode is rated strong. It is the first all-curve episode rated above weak; with prices alone it was moderate.
- **4 December: even more Bitcoin moved onto exchanges.** Deposits were about 91,900 BTC (one-day score 3.7) and withdrawals 64,300 BTC: a net 27,500 BTC onto exchanges, more than on 3 December (net-withdrawal score −8.2, against −6.3). Over the two days, Bitcoin held on exchanges rose by about 48,800 BTC, from 2.73 million to 2.78 million. Ethereum followed the same pattern, though it didn't fall behind the market: a net 79,400 ETH onto exchanges on 3 December and 122,700 ETH on 4 December (deposit scores 2.5 and 2.4). Withdrawals to self-custody didn't rise, so exchange flows show no sign of type 1 moves; the dormant coins that moved to new addresses on 3 December went wallet to wallet, which exchange flows don't capture.
- **4 December: the family score rose, but mostly through the market adjustment.** The secp256k1 one-day exit score reached 5.7, its highest since the baseline years, still below 6.8. In raw terms the two families fell by the same amount (median −15.7% for secp256k1, −15.6% for Ed25519). The secp256k1 coins usually move less than the market, so falling as far as the Ed25519 coins counts as lagging once that is adjusted for. That happens in any crash where everything falls together, so it's weak evidence of an exit from one curve. ETH, on the same curve, didn't lag (score −0.5).
- **3–4 December: Bitcoin fell behind Ethereum, which uses the same curve** (the Bitcoin-against-Ethereum test added on 5 December; section 3, step 11). Beyond what the market explains, Bitcoin was −8.5% on 3 December and −4.6% on 4 December, while Ethereum was +0.6% and +1.6%. The one-day score was 11.3 on 3 December and 7.1 on 4 December, rated strong: Bitcoin's trading volume (z 3.7) and exchange deposits (z 3.9) both rose. The only other unexplained episode since 2022 is a weak one in June 2022. Because Ethereum shares the curve, this points to a worry about Bitcoin itself, such as its dormant exposed-key coins or the pace of a quantum-safe upgrade (the reading Bitfinex Alpha gave), rather than about secp256k1. 4 December's secp256k1 score of 5.7 also appears at the new watch level (step 12).
- **Reading:** this is the pattern a feared elliptic-curve break should produce: elliptic-curve coins sold, coins without elliptic curves bought, and Bitcoin and Ethereum moved onto exchanges on both days. It looks like holders leaving the algorithm rather than only protecting their coins. All of it came after the 2 December statements and the 3 December industry statement, and 4 December also had an AI-stock sell-off and a weak US jobs report. It shows the public reaction, not advance knowledge. The all-curve test caught what the family comparison could not.

**Prediction markets, 3–5 December** (`pm_discover.py` run at 01:11 UTC on 5 December):
- **New markets opened from 14:43 UTC on 3 December**, about 23 hours after the joint statement. None opened on 4 December. New events came in bursts in five of the six topics in the week of 30 November; the exception was quantum computers (one).
  - 14:43: CIRG publishes a second statement.
  - 15:24–15:25: what the briefing Cloudflare's CEO described was, and who found it.
  - 16:16: BIP-360 merged into Bitcoin Core. 16:32: a SHA-256 collision. 17:44: classical or quantum. 17:50–17:56: GitHub post-quantum SSH keys, agencies bringing post-quantum deadlines forward, a Congress hearing.
  - **18:00: "Will secp256k1 be broken by…?"**, the first elliptic-curve market since June. That was 26 hours after the joint statement and 14.6 hours after Prince's first post.
  - 18:47: Kalshi, Satoshi moves coins before 2028.
  - **20:02: "Will ML-KEM be broken by…?"**, the first lattice market, about three days after Anthropic's lattice papers.
  - 20:54: which companies deploy post-quantum signatures by 2028. 21:28: Kalshi, the US brings its quantum-safe deadline forward.
- **What traders expect** (prices at 01:11 UTC on 5 December; daily changes as each platform reports them):
  - The briefing proves to be an elliptic-curve weakness: 44.5% (+10 points in a day), the largest market of its set (US$52,000 traded). RSA weakness 18%, implementation flaw 8.5%, quantum computing advance 6.5%, weakness in post-quantum cryptography 5%.
  - Classical rather than quantum: "revealed as classical" 62%, "quantum" 26.5%, both on under US$400. "Quantum breaks Bitcoin by 31 Dec 2026": 1.1%.
  - secp256k1 broken: 10.5% by 30 June 2027, 57% by end-2027 (+30.5 in a day), 64% by end-2028 (+30). The market resolves Yes on a demonstrated key derivation, a peer-reviewed method, or a statement from NIST, the NSA or CISA. Only US$100–1,200 has been traded on each date, so one or two traders could account for these moves.
  - Who found it: OpenAI 60% (+12.5), Anthropic 52%, Google 6.5%, on US$1,600–4,200 each.
  - Satoshi's coins: Polymarket "in 2026" 4.5% (+0.4) on US$401,000 in 24 hours (usually about US$21,600); Kalshi "by 2027" 4.0%, unchanged, on 192,000 contracts (usually about 4,100). Later dates are higher: 15.5% by June 2027, 19.5% by end-2027. Heavy trading with little price change points to disagreement rather than one-way betting.
  - RSA kept fading: Polymarket's RSA-2048 by end-2026 is 1.8%, and Kalshi's before 2028 is 21% (38% on 3 December).
  - A Bitcoin quantum-safe upgrade: 15.7% by March 2027, 26% by end-2027, 67.5% by end-2028, on US$4,000–66,000 a day after almost no trading before.
- **Reading:** no market moved or opened before the public news. A contract that pays out on an elliptic-curve break existed only from 3 December, so anyone who knew earlier had nothing to bet on. The prices describe what the public now believes, in line with Valsorda's reading of a classical attack on elliptic curves. No lab has confirmed what was found.

**5 December: the first exit from one curve** (6 December run; coin data to 5 December):
- **The secp256k1 family exit cleared the threshold.** Its one-day score was 6.9 (threshold 6.8; 14-day 4.7), with 7 of 8 coins lagging, rated strong: trading volume up (median z 2.4) and Bitcoin exchange deposits up (z 3.3). It is the family test's first episode since the baseline years.
- **This time the split is in the raw prices, not only the market adjustment.** The median secp256k1 coin fell 4.7% (Bitcoin −5.2%, Bitcoin Cash −8.9%, Zcash −9.6%); the median Ed25519 coin rose 0.6%. Ethereum, also on secp256k1, fell 6.5% (exit score 4.2), and XRP, which can use either curve, rose 1.2%. Algorand (+28.9%) and Stellar (+12.9%) rallied, but the Ed25519 median stays near flat without them. The broad elliptic-curve market fell only 2.3% (all-curve score 1.1, no episode).
- **Bitcoin against Ethereum:** Ethereum fell slightly more than Bitcoin beyond the market (−4.5% against −3.5%; one-day −1.3), so 5 December was about the curve rather than Bitcoin alone. The 14-day score (4.0) extends the Bitcoin episode to 3–5 December.
- **Bitcoin exchange flows balanced out.** Deposits stayed high (79,700 BTC, z 3.3), but withdrawals matched them (81,900 BTC), so about 2,200 BTC net left exchanges. Ethereum still saw a net 50,300 ETH onto exchanges.
- **Coins without elliptic curves were bought for a third day** (basket score 5.7; 14-day 6.0): Cellframe +28.7% (6.2, with volume up, extending its episode to 3–5 December, +212% over the three days), Abelian +15.1% (4.1), Quantus about +19% (crude), QRL +4.4%.
- **Reading:** the three days differ. On 3 December Bitcoin fell alone, on 4 December everything fell, and on 5 December the secp256k1 curve fell while Ed25519 held. The selling of secp256k1 came on the day the labs confirmed a weakness without naming it. The link to P-256 was already public: Bruce Schneier's update, on Hacker News by 21:25 UTC on 4 December, said a source had told him P-256 was broken, and the Wall Street Journal later reported the same view. Neither is confirmed. P-256's standard name is secp256r1, and it is the same general type of curve as secp256k1 (short Weierstrass), which Ed25519 is not; whether the market reasoned along those lines is a guess. Like 3–4 December, this is a public reaction: it came after the 2 December statements and the labs' own statement, so it shows nothing about anyone acting early. 5 December is kept out of `events.csv` so the episode stays visible.

**Prediction markets, 6 December** (`pm_discover.py`, 10:15 UTC):
- **The "Satoshi" wallet drove record volume.** Polymarket's "Will Satoshi move any Bitcoin in 2026?" traded US$10.9 million in 24 hours (usually about US$23,100), and Kalshi's "by 2027" 1.2 million contracts (usually about 4,700). The markets resolve on wallets Arkham labels as Satoshi's, and Arkham withdrew the label, so the Yes price stayed low: 6.4% (−0.6 points in a day) on Polymarket, 5.0% on Kalshi. Later dates are higher: 16.5% by June 2027, 19.5% by end-2027, and Kalshi's "before 2028" 16% (6% on 5 December).
- **Who found it:** "revealed as Anthropic's" 92.5% (+43 in a day) and "OpenAI's" 70.5% (+14.5), in line with the joint statement; Google 8.5%. "Details published by 31 Dec 2026" fell to 5.5% (−19.5), in line with the labs withholding their methods.
- **What it was:** elliptic-curve weakness 46.5% (−2), RSA 13.5% (−2), classical 61.5%, quantum 25%. secp256k1 broken: 14% by June 2027, 40.5% by end-2027 (57% on 5 December), 62.5% by end-2028, still on under US$1,300 each.
- **Bitcoin's upgrade:** BIP-360 activated by end-2027 49% (+18.5); a quantum-resistant upgrade activated by March 2027 21% (+4.9), by end-2027 37.5%.
- **No new markets since 21:28 UTC on 3 December**, even after the joint statement.
- **Reading:** traders took the joint statement as confirming the warnings and expect the methods to stay unpublished. They still lean towards an elliptic-curve weakness but have cut their odds of a secp256k1 break by the end of 2027, which fits reports that P-256 is the curve in question. The Satoshi markets show a risk in using them as a signal: they resolve on one company's wallet labels, which can be wrong.

**6–7 December: the split reversed** (8 December run; coin data to 7 December):
- **6 December rebound.** The elliptic-curve market rose 7.3%. The secp256k1 coins rose more (median +7.9%; Bitcoin +8.2%, Bitcoin Cash +15.1%; Ethereum +8.3%) than the Ed25519 coins (median +5.3%; Algorand −4.7%), so the Ed25519 one-day exit score reached 6.1, at the watch level. 5 December's discount on secp256k1 was undone within a day: so far it was a one-day reaction, not a lasting judgement between the curves.
- **7 December was calm:** elliptic-curve market +0.8%, secp256k1 +1.1%, Ed25519 +0.7%. The secp256k1 14-day score eased to 2.7.
- **Bitcoin recovered against Ethereum** (+2.7% and +2.3% beyond the market against +1.7% and +0.5%) and went back to leaving exchanges: a net 4,700 BTC off on 6 December and 10,400 off on 7 December. Ethereum: a net 13,600 ETH onto exchanges on 6 December, then 53,000 off on 7 December.
- **Coins without elliptic curves gave some back** on 7 December (basket score −4.1; Abelian −3.3, Cellframe −6.5), though their 14-day score stays high (4.7).

**Prediction markets, 8 December** (`pm_discover.py`, 11:28 UTC):
- **More confidence in an elliptic-curve weakness:** "Cloudflare warning revealed as an elliptic-curve weakness" 63.5% (46.5% on 6 December), on US$126,000 traded; RSA weakness 11.5%. "secp256k1 broken by 30 June 2027" 32% (14% on 6 December), on US$5,700.
- **New markets** (a burst in the general cryptography topic in the week of 7 December):
  - 7 Dec, 02:59–04:46: whether Bitcoin's, Ethereum's and Solana's cryptography will be broken. All three are priced alike: 10–15% by end-2027, 24–30% by end-2028. So prediction-market traders don't distinguish the curves either. They sit well below "secp256k1 broken by end-2027" (42.5%), presumably because the rules differ.
  - 7 Dec, 19:59: Kalshi, whether the US will require "AI cryptography clearances" (no trades yet), which fits the reported request to keep the work in small teams.
  - 8 Dec, 01:03–01:04: Ethereum and Solana quantum-resistant signature upgrades (Ethereum 52.5% by end-2027, Solana 49%).
- **Calmer elsewhere:** the Satoshi market fell to 2.9% for 2026 (US$464,000 in 24 hours); "Quantum breaks Bitcoin by 31 Dec 2026" 0.8%. "Who found it": Anthropic 59.5% (from 92.5%), OpenAI 62.5%, both small. Agencies bringing post-quantum deadlines forward: NSA 53.5% (from 27%), White House 66.5% (from 37.5%). "BIP-360 merged into Bitcoin Core by end-2027" 56% (from 17%). "CIRG publishes a second statement by 7 December" resolved No.

**The private window, October to 1 December** (from the monitor's scores, checked on 8 December):
The New York Times report means a small group knew of an elliptic-curve weakness from some date in October, and a second lab's group from November, until the 2 December statements. Over 1 October to 1 December:
- **No exit from a family.** The highest one-day exit scores were secp256k1 2.9 (5 October), Ed25519 2.3, ETH 2.4 and XRP 3.9, all far below 6.8. The highest 14-day score was secp256k1's 4.4 on 1 October, whose window covers the September altcoin rotation.
- **No Bitcoin-against-Ethereum signal** (highest one-day 2.6, 14-day 1.2).
- **One broad fall, rated weak:** 14 November (all-curve score 5.6; elliptic-curve market −10.4%). The coins without elliptic curves didn't hold up (score 1.1), and neither volume nor deposits supported it: it looks like an ordinary sell-off. Bitcoin's fall had started in early November, two weeks before the first public rumour, and lies inside the window; the monitor finds nothing in it that separates elliptic-curve coins from the rest.
- **No net selling of Bitcoin.** Bitcoin left exchanges on net in every month (about 57,000 BTC in October and 40,000 in November, after 84,000 in September). The highest deposit score was 1.7 (one-day) and 2.9 (14-day).
- **Two weak leads:**
  - **29 October: a one-day spike in Bitcoin withdrawals from exchanges** (net-withdrawal score 7.7, Bitcoin's highest in the window; a net 23,581 BTC off). Ethereum's withdrawals spiked the same day (score 8.0; a net 304,468 ETH off), which points to a shared cause, such as an exchange moving wallets, a data problem or a general move off exchanges, rather than a worry about Bitcoin alone. One-day spikes are often an exchange moving coins between its own wallets, but moving coins into self-custody is also what a type 1 defence looks like.
  - **Abelian was bought repeatedly through October:** one-day inflow scores of 8.2 (2 October), 14.6 (8 October), 13.0 (16 October), 7.9 (25 October) and 6.7 (27 October). Only 16 October was flagged, because volume rarely rose; Abelian trades about US$20,000–35,000 a day, so a few buyers explain it. Cellframe had a 5.8 on 11 October with volume up (6.4). These come after Drake's 7 October warning, which offers a public explanation.
- **The early-October run in coins without elliptic curves** (QRL 1 October, the whole group 2 October) may fall before or after the discovery; the exact October date isn't public.
- **Reading:** the monitor still rules out a large, broad exit during the window. It can't rule out what the NSA's request implies: a few people, acting quietly. The two leads are worth checking but are weak on their own.

**Who has been told, and when** (as of 11 December):
Each closed briefing puts non-public information in the hands of a new group, the situation this project was set up to watch. Known so far, in order:
- **The lab teams:** Anthropic's from October, OpenAI's from November (New York Times). The NSA reportedly asked both to keep the work in small teams.
- **The US government:** the labs say they reported the findings promptly; the dates aren't public.
- **The UK government:** the National Cyber Security Centre's chief technology officer said on 3 December that the discovery is new and valid, so the UK had been briefed by then.
- **Companies:** by 2–3 December, the eight companies behind the industry statement, at least some of them briefed (Cloudflare's CEO: "we were briefed on something").
- **The lattice result** (separate, published 30 November): the Lattice Frontier Workshop's participants from 16–17 November, and Charles Hoskinson before publication.
- **The House Homeland Security Committee:** a classified briefing on 9 December. One member said it held nothing inconsistent with public reporting, but members now presumably know more than the public about what was found.
- **Still to come:** the Senate Intelligence Committee (members say they haven't been briefed; its incoming chairman wants a full-committee briefing), Senate Homeland Security, and further agency briefings to Congress.
- **Acting on what is public:** institutions are now moving on the public warnings. Upbit moved its customers' Bitcoin to new cold wallets on 10 December, citing the changing cryptographic environment. That is a type 1 defence, announced openly, after the warnings: not a sign of advance knowledge. Others followed: Bitget (from 14 December), Coinbase (since 4 December, large moves from 16 December) and Binance (about 340,500 BTC by one estimate; the rest by end-March).

For the monitor, each briefing starts a window in which a new group knows more than the public. The days after 9 December show nothing: secp256k1 −1.3 on 9 December, Ethereum ahead of the market, and the coins without elliptic curves cooling. Later briefings should be added to the timeline when their dates are known, and the following days checked; they should stay out of `events.csv`. Trading by briefed officials would show only in individual disclosures, which this project doesn't use: it works with aggregate data only.

**8–10 December, briefly:**
- **Coin data:** quiet. Family scores 0.7 and −1.3, no new episodes; the elliptic-curve market −0.2% and +1.8%. The coins without elliptic curves cooled (one-day −1.4 and −2.0; 14-day down to 3.6 from 6.0). Bitcoin's 14-day deposit score stays at 3.1, left over from 3–5 December; Bitcoin has left exchanges on net since 6 December.
- **Prediction markets** (22:56 UTC on 10 December): "revealed as an elliptic-curve weakness" fell to 47.5% (63.5% on 8 December; no cause found), "quantum" to 6.5%. "Details published by 31 Dec 2026" rose to 46.5% (12.5%). "secp256k1 broken by end-2027" fell to 28.5% (42.5%). An Ethereum quantum-resistant upgrade by end-2027 rose to 73.5%, against 38.5% for Solana and 27.5% for Bitcoin. The Congress-hearing markets resolved Yes. No new markets since 01:04 UTC on 8 December.

**10–12 December, briefly:**
- **Record Bitcoin "withdrawals" from Upbit's migration.** Coin Metrics shows a net 206,000 BTC off exchanges on 10 December and 187,000 on 11 December; the previous record was 52,000 (November 2022). Its count of Bitcoin on exchanges fell from 2.75 million to 2.39 million. Coin Metrics recognises exchange wallets by known addresses, so coins moved to new, unlabelled addresses look as if they have left. The two-day total (about 393,000 BTC) is about twice the larger figure reported for Upbit, so other exchanges may have rotated wallets too; not checked. Bitcoin's 14-day withdrawal score reached 18.7 and will stay inflated for about two weeks (see Limitations).
- **Prices:** the elliptic-curve market fell 4.0% on 10 December, with Bitcoin 3.8% below the market and Ethereum flat (Bitcoin-against-Ethereum one-day score 3.8). The same day as Upbit's large transfers; daily data can't show whether they were the cause. A new Bitcoin-against-Ethereum 14-day episode on 11 December (score 4.4) is rated weak only because the withdrawal score, inflated by Upbit, counts against it. Family scores stayed quiet (0.5 and 0.7).
- **Elsewhere:** Ethereum moved the other way, a net 67,000 and 110,000 ETH onto exchanges (cause not found). QRL shows a 14-day inflow episode (6.4) from steady buying on little volume.
- **Prediction markets** (11:12 UTC on 12 December): "classical" 76.5% and "elliptic-curve weakness" 53%; "details published by 31 Dec 2026" back to 20.5%. A Bitcoin quantum-resistant upgrade in 2026 0.4% (on US$53,000 traded in a day); "BIP-360 merged by end-2027" 37.5% (from 57%), against 80.5% for Ethereum's upgrade by end-2027. No new markets since 8 December.

**12–16 December, briefly:**
- **The Upbit artefact reaches deposits.** On 12 December Coin Metrics shows a net 87,000 BTC onto exchanges and its exchange balance rises by the same amount, which looks like it starting to label some of Upbit's new wallets. So the 14-day deposit score (4.0–4.1) is inflated too, as well as the withdrawal score (16.5 on 15 December).
- **Bitcoin kept falling behind Ethereum.** The 14-day Bitcoin-against-Ethereum episode now runs from 11 to 15 December: over 14 days, Bitcoin −13.5% beyond the market, Ethereum +1.6%. Bitcoin fell 4.2% on 14 December and 2.9% on 15 December (one-day score 3.1), the day Zhang submitted his paper. It is rated weak only because of the inflated withdrawal score; without it, volume and deposits would support it and nothing would count against.
- **Elsewhere:** family scores quiet (−1.4 to 0.9); the elliptic-curve market −4.5% on 14 December, short of an episode. Abelian fell 43% on 15 December (one-day score −15.5) on about US$40,000 of volume; cause not found. Ethereum saw another net 85,000 ETH onto exchanges on 15 December. 16 December, the paper's publication day, isn't in the coin data yet.
- **Prediction markets** (21:52 UTC on 16 December; Kalshi incomplete): a Bitcoin quantum-resistant upgrade by March 2027 fell to 6.3% (−4.8 in a day), while Ethereum's by end-2027 rose to 84%. "Elliptic-curve weakness" 45%, RSA 8.7%, "classical" 84.5%; "secp256k1 broken by end-2027" 34.5%. "Who found it": Anthropic 45% (−23), OpenAI 59.5% (−16), on thin volume. No new markets in the week of 14 December, the first empty week since mid-November, even after Zhang's paper. Polymarket shows "Anthropic announces a Millennium Prize solution by 31 Dec" at 100% while Kalshi traders put a similar question at 6%: the venues seem to disagree on whether Alpöge's Riemann announcement counts.

**16–18 December, briefly:**
- **More exchange migrations, more false "withdrawals".** A net 42,200 BTC off exchanges on 16 December and 700 on 17 December, the start of Coinbase's announced round of cold-wallet moves (figures as revised by Coin Metrics by 19 December; first reported as 30,700 and 55,800; revised again by 22 December to 60,200 and 98,300); the 14-day withdrawal score reached 23.7. Together with Upbit, Binance and Bitget, this is why the exchange-flow signals can't be read until about the end of March (see Limitations).
- **No reaction to Zhang's paper** on 16 December: family score −0.2; Bitcoin −0.2% and Ethereum −1.2% beyond the market. On 17 December the elliptic-curve market rebounded 4.2%; secp256k1 lagged slightly (2.5) and Bitcoin trailed Ethereum again (−1.1% against +2.3%). The 14-day Bitcoin-against-Ethereum episode ended on 16 December.
- **The coins without elliptic curves have fully cooled:** 14-day basket score −0.1, from 6.0 on 5 December.
- **Prediction markets** (13:02 UTC on 18 December): "revealed as an elliptic-curve weakness" back up to 64.5% (+19 in a day; no trigger found) and "revealed as OpenAI's" down to 48%. Solana's quantum-resistant upgrade by end-2027 72.5% (+22.5), Ethereum's 84%, Bitcoin's 44% (but 3% by March 2027). The "Bitcoin's cryptography broken" contracts drew heavy trading with little price change (7.5% by June 2027). "US requires AI cryptography clearances by April 2027" 17% (from 0). No genuine new markets: two chess tournaments matched only because of a player named Erdős, now fixed.

**18–19 December, briefly** (from the new daily briefs):
- **Coin Metrics revised recent Bitcoin flows.** Re-downloaded days changed a lot: net Bitcoin onto exchanges on 14 December went from −7,700 to −3,600, on 15 December from −2,700 to +1,600, on 16 December from −30,700 to −42,200, and on 17 December from −55,800 to −700. The 14 December exchange balance was revised up by about 25,000 BTC. This is probably Coin Metrics labelling the exchanges' new wallets and recomputing past days. 18 December shows a net 64,800 BTC off, likely more of Coinbase's migration and also open to revision.
- **Bitcoin keeps trailing Ethereum.** One-day Bitcoin-against-Ethereum scores of 3.1 (15 December), 3.7 (17 December) and 3.0 (18 December), each under the threshold of 4, with the 14-day score below 3, so nothing was flagged. But Bitcoin has trailed Ethereum on most days since 3 December. On 18 December the elliptic-curve market rose 2.5%; family scores were quiet (1.2); no new episodes.
- **Prediction markets** (11:30 UTC on 19 December): a Bitcoin quantum-resistant upgrade by end-2027 rose to 53.5% (+9.5 points, on US$7,700 traded), against 86.5% for Ethereum's and 84% for Solana's. "Bitcoin's cryptography broken by end-2027" 12.5% (+3), on US$12,000; "briefing was an elliptic-curve weakness" 66.5%. In thin markets, "ML-KEM broken by end-2027" fell to 15.5% (−10.5), "CIRG second statement by end-2026" to 9% (−7), and "who found it" churned (Anthropic 50%, OpenAI 54%, Google 0.9%). "secp256k1 broken by end-2027" traded US$1 in a day, so its 28.5% says little. No new markets.

**19–21 December, briefly** (added 21 December):
- **OpenAI claims the Birch and Swinnerton-Dyer rank conjecture.** OpenAI added four manuscripts to its public `openai/math` repository. They include an 896-page paper, credited to "OpenAI" and written by an unreleased internal model. It claims the rank part of the conjecture, one of the seven Millennium Prize problems. Outside checking (updated 22 December) covers the computer-checked version only: MIT mathematician Andrew Sutherland reported on 20 December that all his checks of the Lean proof passed. No detailed human review of the 896-page paper has been reported, it isn't peer reviewed, and the conjecture's full formula over the rational numbers was still open (OpenAI claimed it on 27 December; see "26–28 December"). Kalshi closed its Birch and Swinnerton-Dyer market at 19:09 UTC on 21 December and settled it Yes; its rules accept reporting by two approved news sources, so that isn't mathematical confirmation. Like Anthropic's Riemann proof in November, this result was known inside a lab before release, so it tests whether markets moved before disclosure.
- **Timeline** (UTC, 20 December; GitHub's API, Kalshi's anonymous trade feed, Polymarket's minute prices, Hacker News, and X post IDs):
  - **00:31:14 / 00:37:23:** commit `82134501` written (author and committer times). It isn't in the pull request that was merged, so it was probably pushed to a branch that was later replaced. alphaXiv copied the paper from this commit.
  - **00:40:33:** the first buying on Kalshi's "any AI lab solves a Millennium Prize problem before 2027", at 10¢. At 00:41:22, Kalshi's "Birch and Swinnerton-Dyer resolved before 2027" jumped from 9¢ to 54¢ within one second.
  - **00:57:** Polymarket's "Birch and Swinnerton-Dyer solved by end of 2027" began rising from 51.5%.
  - **00:59:15:** the first Hacker News submission, linking the alphaXiv copy.
  - **01:14:40 to 01:19:36:** the final commit (`da599f2c`); the branch appeared at 01:17:48; pull request #10 was opened at 01:18:51 and merged at 01:19:36.
  - **01:19:41:** Dan Roberts' "millennial update" post on X, the first announcement. Sam Altman posted at 01:23:44.
- **Reading.** The markets moved 38 minutes before the first post on X. But they moved about 3 minutes after the commit was written, and before alphaXiv's copy reached Hacker News. That fits traders, or bots, watching a public repository that has been followed closely since OpenAI's bulk release in October. But it doesn't rule out advance knowledge: buying began at 00:40:33, and the commit is only known to have been public by 00:59:15. The commit time comes from the committer's own clock and doesn't show when it was pushed.
  - **One gap:** when that commit became public is known only to lie between 00:37:23 and 00:59:15. GitHub's event feed was filled by later stars and doesn't reach back that far.
  - **Money involved:** before the merged branch appeared at 01:17:48, buyers spent about US$3,100 across three Kalshi markets.
  - **No earlier drift:** the Birch and Swinnerton-Dyer market's previous trade was on 17 December, and the AI-lab market traded flat at 10¢ on 18–19 December.
- **Bearing on cryptography.** The conjecture concerns rational points on elliptic curves over the rational numbers. Key security rests on the discrete logarithm on curves over finite fields, and no direct link is known. Yet "briefing was an elliptic-curve weakness" fell 12.5 points to 54% that day. Traders may have connected the two, but that's a guess.
- **Satoshi markets.** Trading was unusually heavy on 20 December: US$158,800 on Polymarket's "Satoshi moves Bitcoin in 2026" (2.3%), US$104,700 on "by June 2027", and 69,800 contracts on Kalshi's version. No new move by a wallet labelled as Satoshi's was found. Kalshi's "before 2028" contract was listed at 64%, but that last price came from one order that swept a thin order book at 21:14:26 UTC. The trades around it were at 21–25%. Much of the Polymarket trading may be bets on how the disputed resolution of 5 December's mislabelled-wallet move is settled, not on any Satoshi wallet moving now. After two disputed attempts to resolve the 2026 market Yes, Polymarket said a label later judged wrong won't count, and a token-holder vote now decides. The market expires on 31 December, so heavy trading is likely to continue, and its attention flag says little about Satoshi's coins.
- **Coin data (19 December):** quiet. The elliptic-curve market rose 2.9%, Bitcoin against Ethereum scored −0.4, and a net 1,300 BTC left exchanges. 17–18 December's flows were unchanged in the 21 December run, but the 22 December run revised them heavily: net Bitcoin off exchanges is now 60,200 on 16 December (was 42,200), 98,300 on 17 December (was 700), 85,600 on 18 December (was 64,800) and 8,600 on 19 December (was 1,300).
- **New tools (21 December).** `pm_discover.py` now times big market moves to the minute and watches AI labs' public maths repositories (`pm_repos.csv`). Polymarket's price history moved to a new address (see Limitations).

**20–24 December, briefly** (added 25 December):
- **No exit.** No new episode, and no 14-day score of 3 or more. The elliptic-curve market moved −1.7%, −3.5%, +3.6% and −1.4% on 20–23 December. On 22 December the secp256k1 coins rose more than the Ed25519 coins (one-day score −3.4), the opposite of an exit from Bitcoin's curve, and Bitcoin beat Ethereum (−3.2).
- **The 22 December rally followed Anthropic's notes.** Anthropic published `anthropics/crypto-notes`, a collection of cryptography notes, many signed "By Claude". One reviews the Bitcoin upgrade that ten developers proposed on 7 December; another covers post-quantum designs for Zcash. Bitcoin rose 7.0% that day and Zcash 28.8%, then fell 2.3% and 9.3% on 23 December. Times (UTC, 22 December):
  - **18:49:43:** the repository's only commit (committer's clock). **19:17:42:** its last push (GitHub's clock). When it became public isn't known: GitHub shows it was created on 3 December, and its event feed is filled by later stars.
  - **19:53:** Zcash starts to rise, by 12.7% in 10 minutes (Coin Metrics minute prices). **19:56:29:** first Hacker News submission.
  - **20:19:** Bitcoin starts its fastest rise, 2.4% in 10 minutes. It went from about US$45,300 at 19:50 to US$48,700 at 23:00.
  - **Reading:** Zcash moved about three minutes before the first Hacker News submission, but after the last push. The likeliest trigger is an earlier public post, such as one on X, which wasn't checked. News coverage credits the notes for the rally. `pm_discover.py` missed the release because it didn't watch this repository; it was added to `pm_repos.csv` on 25 December.
- **Unexplained: the "elliptic-curve weakness" market, 22 December** (Polymarket minute prices, UTC). "Cloudflare warning revealed as an elliptic-curve weakness by March 31?" moved in two steps:
  - **14:41–15:04:** from 55.5% to 83.5%, then back to between 61% and 79.5% by 17:44.
  - **23:30–23:31:** from 71.5% to 99.5%. "Finding revealed as classical" jumped from 49.5% to 99% in the same minute, and closed as Yes at 23:46:51. The elliptic-curve market was still open at 00:13 on 25 December, at about 100%.
  - **Size:** its total trading rose from about US$294,000 on 22 December (03:30) to US$1.1 million by 25 December (00:13), so this wasn't one small trade. The "classical" market is tiny (US$1,600 in total).
  - **What was checked:** Hacker News submissions from 08:00 on 22 December, news coverage, and Anthropic's Bitcoin and Zcash notes. None gives a public trigger for either step or a new official confirmation. The notes can't explain the first step: their commit came four hours later. X wasn't checked, nor was the evidence Polymarket used to settle the "classical" market.
  - **Coins didn't react at 14:41.** Bitcoin was US$45,333 at 14:41 and US$45,388 at 15:05; Zcash was US$609 and US$606. Traders in the coins saw no news, or didn't think it mattered.
  - **Reading:** this is the largest prediction-market move the project has seen with no public trace found before it. Smaller ones have happened: this market rose 19 points in a day by 18 December with no trigger found, and Anthropic's Millennium Prize market rose 13 points in late October. It is recorded as unexplained. A post on X, or a dispute over what already counted as confirmation under the market's rules, would explain it without any advance knowledge.
- **Other prediction markets** (00:13 UTC on 25 December): a Bitcoin quantum-resistant upgrade by end-2027 rose to 74% (55.5% on 22 December), mostly late on 24 December; Ethereum's was 86% and Solana's 93%. "secp256k1 broken by end-2027" fell to 20% (31.5%), on US$141 traded in a day. "Briefing details published by 31 March 2027" fell to 15% (44.5%), but on US$5 in a day, with the price flickering. "Satoshi moves Bitcoin in 2026" was unchanged at 1.8%. No new markets since 8 December.
- **Exchange flows, still unreliable.** Bitcoin: a net 1,200 BTC onto exchanges on 22 December and 52,500 off on 23 December, during the cold-wallet migrations. Ethereum: a net 157,300 ETH off, then 128,000 back on, which looks like wallets being shuffled rather than selling (an inference).
- **Abelian collapsed.** It fell about 79% between 14 and 20 December, on US$2,000–40,000 of trading a day; no cause was found. CoinGecko has no price for it after 22 December. If that continues, the test for coins without elliptic curves will rest on fewer coins.
- **Zhang's paper has follow-ups.** One tracking page counts 18 further manuscripts and reviews by 20 December. By their authors' own estimates, none beats the best known method on any key in use.

**24–26 December, briefly** (added 26 December):
- **The "elliptic-curve weakness" market settled Yes** at 00:35:43 UTC on 25 December. That isn't official confirmation. Its rules accept a statement by Cloudflare, Matthew Prince or whoever made the finding, or "a consensus of credible reporting", including reporting that relies on unnamed sources. No new official statement was found, and the evidence Polymarket used wasn't seen.
  - **What it means for 22 December:** traders betting on how the rules would treat reports already published is now a more likely explanation. It fits the 23:31 jump best, because the "classical" market closed 15 minutes later. The 14:41 move still has no known trigger.
- **Coins: quiet.** With all 19 coins priced, the elliptic-curve market rose 2.5% on 24 December and 0.3% on 25 December. No new episode, and no 14-day score of 3 or more. A net 38,900 BTC left exchanges on 24 December and 3,000 on 25 December, still unreliable during the wallet migrations.
- **Abelian has probably dropped out of the data.** CoinGecko last updated it on 23 December and lists no exchange trading it, so the test for coins without elliptic curves rests on fewer coins.
- **Prediction markets:** a Bitcoin quantum-resistant upgrade by end-2027 fell from 74% to 61.5%, starting at 01:51 UTC on 25 December, on US$5,200 traded in a day; no trigger was found. "Satoshi moves Bitcoin in 2026" fell to 1.1% on US$486,700 in a day, with its settlement still disputed and the deadline on 31 December. No new markets.

**26–28 December, briefly** (added 28 December):
- **Coins: quiet.** The elliptic-curve market fell 1.8% on both 26 and 27 December, with no new episode. The coins without elliptic curves are lagging (14-day score −3.0), the opposite of a flight from elliptic curves, though the score now rests on fewer coins.
- **OpenAI claims the full Birch and Swinnerton-Dyer formula.** It added eight manuscripts with Lean formalizations to `openai/math` (pull request #11, opened at 07:08:38 and merged at 07:10:01 UTC on 27 December), for elliptic curves over the rational numbers and abelian varieties over number fields. The claim on 20 December covered only the rank part. No outside check was found yet. As before, it concerns curves over the rational numbers, not the finite-field discrete logarithm that key security rests on. A Kalshi market on the next Millennium Prize problem opened at 14:51 UTC, after the release.
- **Prediction markets: small moves, no triggers found.** "Finding revealed as OpenAI's" fell from 67% to 33% from 05:58 UTC on 28 December, on US$1,300 traded in a day. "BIP-360 activated by end-2027" fell from about 25% to 12.5% from 12:44 UTC on 27 December, on US$4,600. "CIRG second statement by 31 January" rose to 39%, on US$1,300. "Satoshi moves Bitcoin in 2026" faded to 0.4% as its deadline nears.

**28–31 December: the agencies name the algorithms** (added 31 December):
- **The statement (30 December).** The "USG Follow-Up Joint Statement on Post Quantum Cryptography" is signed by ODNI, ONCD, the NSA, CISA and NIST. It attributes the risk to mathematical discoveries by US frontier AI labs, without naming them. It follows the 2 December statement, which named no algorithm.
  - **"Should be mitigated immediately":** DSA, deprecated Diffie-Hellman groups (IKE groups 22, 23 and 24) and elliptic-curve pairing-based cryptography.
  - **"Should be quickly transitioned":** prime-field elliptic curves other than P-384 and P-521, for example ECDH P-256, ECDSA P-256 and Ed25519.
  - **Not said:** it mentions neither RSA nor secp256k1, gives no cost for an attack, and doesn't say whether the attack is classical or quantum. The methods remain unpublished.
- **What it means for this project.** Secp256k1 falls in the second category, though it isn't named, and Ed25519 is named. A comparison of the two families can't see a problem they share, so the all-curve test is the one to watch. Ethereum is exposed twice: its accounts use secp256k1 and its validators sign with BLS12-381, a pairing-based scheme.
- **Timing (UTC, 30 December).** First Hacker News submission of the statement at 22:10:02; NIST's page was last modified at 21:55. Earlier, at 20:41, developer Matt Corallo said the "Waystone" upgrade proposal would let wallets use secp256k1 on its own, which brought it close to the rival "Hashstone" proposal.
- **Before the statement: no exit in the coins.** The elliptic-curve market moved −1.1%, −1.0% and +2.6% on 28–30 December. No new episode, and no 14-day score of 3 or more on 30 December. The coins without elliptic curves were lagging (14-day score −2.4).
  - **Weak lead: Ethereum.** A net 160,400 ETH moved onto exchanges on 28 December, two days before the statement. Gross deposits were not unusual (score 1.3); the net figure is large because withdrawals were low. Flows remain unreliable, and Ethereum didn't fall behind other coins.
- **After the statement: prices rose.** Bitcoin was about US$48,300 at 20:35. It was up 0.2% by 21:15, half an hour after the Waystone news, and 1.1% by 22:00. Its fastest rise, 1.9% in 10 minutes, began at 22:03. It was up 5.7% by 07:30 on 31 December. News coverage credits the Waystone agreement. The timing doesn't separate the two causes.
- **Prediction markets before the statement: small moves, none convincing.**
  - "secp256k1 broken by end-2027" jumped from 27% to 70.5% between 19:37 and 19:51 on 28 December, then fell back to 30% by 21:55. Only about US$2,500 traded between 26 and 31 December. No trigger was found.
  - "Quantum breaks Bitcoin by end-2027" rose from 8% to 14% at 14:00 on 30 December, on US$2,900 in a day.
  - "Finding revealed as Anthropic's" fell from 37.5% to 23.5% at 21:16–21:21 on 30 December, on US$2,600 in a day. The statement names no lab.
- **Prediction markets after it:** the Bitcoin quantum-resistant upgrade markets rose, to 70% by end-2027 and to 36.5% by June 2027 (as high as 52% on 31 December). Both moved after the Waystone news and the statement. "Satoshi moves Bitcoin by end-2027" reached 35% on 31 December and was 27% at 07:36, on US$51,400 in a day.

## 5. Limitations

- **The all-curve test needs the coins without elliptic curves to be bought.** If holders leave elliptic-curve coins for cash or stablecoins, and the post-quantum coins fall with the rest of crypto, an elliptic-curve break looks exactly like an ordinary crash. The post-quantum coins are also too small and noisy for merely holding steady to count. Before late 2025 there's no price data for them at all.

- **A break of every elliptic curve at once is hard to see.** The family comparison detects money leaving one curve family for another. If both 256-bit families are affected, it cancels out, leaving only the destination watch and Bitcoin's and Ethereum's exchange flows (see "December 2026").
- **Small actors are mostly invisible.** Crypto trades tens of billions of dollars a day. A few people moving even large personal holdings will not stand out from normal market swings. The calibrated monitor can only rule out large, broad exits. The New York Times reports that the NSA asked Anthropic and OpenAI to keep their elliptic-curve work in small teams, which is exactly this case.
- **Exchange wallet migrations look like withdrawals.** Coin Metrics' exchange flows depend on its labels for exchange addresses. When an exchange moves coins to new addresses, as Upbit did on 10 December, the move shows as a huge withdrawal until the new addresses are labelled. That inflates the withdrawal scores for about two weeks, and the "withdrawals up: looks like type 1" check then counts against any real exit, lowering its rating. Until this is handled in the code, read flow-based support and objections from 10 to about 24 December with care. When Coin Metrics then labels the new addresses, the same coins show up as deposits (a net 87,000 BTC onto exchanges on 12 December), so deposit scores are inflated too. Upbit was the first of several: Binance, Coinbase and Bitget are migrating too, with Coinbase aiming to finish by 19 January and Binance by the end of March 2027. Exchange-flow signals (deposits, withdrawals, and the ratings that use them) should be treated as unreliable from 10 December until about the end of March.
- **Recent exchange flows are provisional.** Coin Metrics revises recent days' flows and exchange balances, sometimes heavily (17 December's net Bitcoin flow was first −55,800, then −700 in the 19 December run, then −98,300 in the 22 December run). `cm_monitor.py` re-downloads only the last 3 days on each run, so later revisions to older days are missed. Treat the latest few days' flows as provisional, and figures quoted from older runs as possibly out of date.
- **Silent exits:**
  - moving to cash, gold or other traditional assets leaves no trace in crypto data;
  - exits into stablecoins on Ethereum or Tron stay on secp256k1, so they don't register as leaving it;
  - private over-the-counter trades never show up as exchange flows.
- **Free data gaps:**
  - exchange flows are free only for Bitcoin and Ethereum;
  - Solana, NEAR, Aptos and Sui have price and volume only;
  - CoinGecko's free history covers just the last year.
- **Prediction markets only help where a contract pays out on the secret.** Few do, and they are tiny (see "Prediction markets").
- **Polymarket is blocked in Australia.** Since August 2025 the ACMA has directed Australian internet providers to block Polymarket, and they do it at the DNS level, so `pm_discover.py` fails for Polymarket on an ordinary Australian connection. Its lookups have to go to a public resolver (see the note at the top of `pm_discover.py`).
- **Polymarket's old price-history links are dead.** The hourly and daily price links in Sources up to 19 December (`clob.polymarket.com/prices-history`) have answered HTTP 410 since about 20 December, and the figures quoted from them were read while they worked. The same series is now at `data-api.polymarket.com/v2/prices-history`, by token ID, at one-minute resolution.
- **Market timings are minute-level; coin timings are daily.** Prediction-market moves can now be set against GitHub, Hacker News and X times to the minute. Coin prices and flows are still daily, so a coin move can only be placed on a day.
- **Kalshi volumes are contracts, not dollars.** Each contract pays US$1 if it wins, and a Yes costs its price: 94,900 contracts at 2¢ cost about US$1,900. Until 22 December the script and this report showed Kalshi's contract counts with a dollar sign, which greatly overstated the money in low-priced markets. They can't be compared directly with Polymarket's dollar volumes.
- **Thin markets can show misleading prices.** On a thin Kalshi market, one order can sweep the book and leave a last price far from where trading settles (Satoshi before 2028: 64% listed, 21–25% traded). The brief now warns when this happens.
- **Lattice-based schemes are not beyond suspicion.** Anthropic's July findings targeted HAWK, a lattice-based scheme. Hash-based coins such as QRL are the cleaner destination.
- **Events lists are subjective.** That is why they are kept out of calibration, and why destination episodes are never hidden.

## 6. Next steps

1. ~~Add Quantus and Cellframe to the destination watch.~~ **Done (30 November).** The move was sector-wide on 2 October, and Quantus led from 27 September (see "Was it only QRL?").
2. ~~Check what was said publicly from 27 September to 2 October.~~ **Done (30 November).** No trigger was found for 1–2 October itself, but Buterin's 27 September essay, OpenAI's pre-announced maths release and Quantus's listing run explain the timing well enough (see "What was public before the warning"). Still open: search X directly for posts on 30 September – 2 October that named several post-quantum coins together. The news search couldn't reach X.
3. **Run the monitor daily, and recalibrate the destination watch** once its locally cached history passes a year.
4. **Run a power test:** plant exits of known size into the real data to state the smallest exit the monitor can detect.
5. **Deploy canary addresses** for secp256k1, Ed25519 and BLS12-381. Market data can't see small insiders, but canaries detect anyone *using* a break, of any size.
6. **Run `pm_discover.py` daily.** The `--backfill` run is done (1 December, twice; the second run, with the fixed script, also covered the Polymarket topic listings). Then:
   - check the time of Kobeissi's "not RSA" post against the RSA-2048 market's drop between 08:00 and 09:00 UTC on 30 November;
   - find the cause of the Anthropic Millennium Prize market's rise from 8.5% to 21.5% on 26–30 October;
   - check the post times of the 24 November "factoring in P" and "P=NP" claims against the P vs NP market's jump, visible by 00:00 UTC that day.
7. ~~Run `cm_monitor.py` once Coin Metrics has 3 December.~~ **Done (5 December)**, with prices to 4 December (see "December 2026"). The 09:38 UTC re-run added Bitcoin's and Ethereum's 4 December exchange flows, which raised the 4 December all-curve episode to strong. Keep 2–4 December out of `events.csv`: a listed event would hide nearby family-exit and all-curve episodes.
8. ~~Add a test for a break of every elliptic curve at once.~~ **Done (3 December):** see section 3, step 10. Original note: all elliptic-curve coins together against the destination coins (or against the market median), so that a shared fall doesn't cancel out.
9. ~~Find the times of the 2 December statements.~~ **Done (5 December)**: see the December timeline. Still open: Anthropic and OpenAI confirmed on 5 December that they found weaknesses, but not in which algorithm. Watch for the algorithm being named (the Wall Street Journal's sources point to P-256), for whether secp256k1 keeps lagging Ed25519 (it didn't on 6 December: the split reversed), and for the secp256k1 and Cloudflare-briefing markets resolving. Update (31 December): US agencies named the affected categories on 30 December, and the Cloudflare elliptic-curve market settled Yes on 25 December. The labs haven't published their methods. The secp256k1 market is still open.
10. **Look for a free daily count of long-dormant coins moving**. Coin Metrics' free tier has no active-supply or dormancy metrics (checked against `coinmetrics_catalog.csv` on 3 December), so another source is needed, as an aggregate signal of type 1 defensive moves (no tracking of individual wallets). Lead (17 December): CryptoQuant publishes Bitcoin's supply at addresses with visible public keys, which fell by 919,000 BTC by 15 December. Check whether it is free and whether exchange migrations can be separated out.
11. **Re-examine the private window (October to 1 December)** now that the New York Times has dated it: find the date of Anthropic's October discovery if it becomes public, and set it against the early-October run in coins without elliptic curves; check whether the 29 October withdrawal spike, in both Bitcoin and Ethereum, was one exchange moving coins between its own wallets (an aggregate per-exchange figure, if a free source has one, not individual wallets); and look again at Abelian's October buying.
12. **Track closed briefings.** Record the date of each new briefing (Senate Intelligence, Senate Homeland Security, agencies to Congress) in the December timeline and check the following days for moves that come before public detail. Keep briefing dates out of `events.csv`.
13. **Exchange wallet migrations.** Check whether exchanges other than Upbit rotated cold wallets on 10–11 December, and watch for Coin Metrics relabelling the new addresses. A list of known migration days, left out of the flow scores, was considered on 12 December and deferred. Since 12 December the artefact affects deposits too, which strengthens the case for revisiting it. Update (19 December): with Binance, Coinbase and Bitget migrating until about end-March, a list of individual days won't be enough. The likelier fix is an option to stop exchange flows counting for or against ratings from a chosen date (10 December); not yet done.
14. **Re-time the Riemann hypothesis announcement to the minute.** The November check used 12-hourly prices. Polymarket's new price history and Kalshi's trade feed now allow a minute-level comparison with the first public trace of Alpöge's announcement, which still needs to be found.
15. **Watch preprint servers.** arXiv and IACR ePrint are now reachable. A daily check of new cryptography (`cs.CR`) and number-theory (`math.NT`) papers on elliptic curves, discrete logarithms or lattices could join the `pm_discover.py` brief, as the lab repositories have.
16. **Find what moved the "elliptic-curve weakness" market on 22 December.** Search X for posts just before 14:41 and 23:30 UTC, and find the evidence Polymarket used to settle the "classical" market (23:46 that day) and the elliptic-curve market (00:35 on 25 December). If either step follows a public post, it is a reaction. Also find when `anthropics/crypto-notes` became public, against Zcash's rise at 19:53.
17. **Watch the days after the 30 December statement.** Run `cm_monitor.py` once 31 December and 1 January are complete. Look first at the all-curve test, the coins without elliptic curves, and Ethereum, whose validators use pairing-based signatures. Keep the statement out of `events.csv`: it would hide family and all-curve episodes for three weeks.

## Sources

Added 31 December (28–31 December data):
- NIST, USG Follow-Up Joint Statement on Post Quantum Cryptography (30 Dec 2026): https://www.nist.gov/news-events/news/2026/12/usg-follow-joint-statement-post-quantum-cryptography
- NSA, the same statement: https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4687735/ (link from Hacker News; not read)
- Hacker News, first submission of the statement (item 51125217, 22:10:02 UTC, 30 Dec): https://news.ycombinator.com/item?id=51125217
- Cointelegraph via TradingView, which blockchains use the flagged algorithms: https://www.tradingview.com/news/cointelegraph:7029620ae094b:0-nsa-names-cryptographic-algorithms-at-risk-from-ai-advances/
- Bitcoin Magazine, Waystone's compromise (30 Dec 2026; read as a search excerpt): https://bitcoinmagazine.com/news/waystone-compromise-bitcoin-post-quantum-upgrade
- Coin Metrics Community API, minute reference rates, 30–31 Dec: https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=ReferenceRateUSD&frequency=1m&start_time=2026-12-30T13:00:00Z&end_time=2026-12-31T07:40:00Z

Added 28 December (26–28 December data):
- GitHub, openai/math pull request #11, December 25 manuscripts (times from the GitHub REST API): https://github.com/openai/math/pull/11
- TokenPost, why curves over the rational numbers are a different problem from Bitcoin's (20 Dec 2026): https://www.tokenpost.com/news/technology/79148

Added 26 December (24–26 December data):
- Polymarket, "what was found?" (rules and settlement time): https://gamma-api.polymarket.com/events?slug=cloudflare-ceos-encryption-warning-what-was-found
- CoinGecko, Abelian (last update and exchange listings): https://www.coingecko.com/en/coins/abelian

Added 25 December (20–24 December data):
- GitHub, anthropics/crypto-notes (creation, push and commit times from the GitHub REST API; notes 000011 on Bitcoin and 000012 on Zcash): https://github.com/anthropics/crypto-notes ; https://api.github.com/repos/anthropics/crypto-notes
- Hacker News, first submission of the notes (item 51012335, 19:56:29 UTC, 22 Dec): https://news.ycombinator.com/item?id=51012335
- Bitcoin Magazine, Claude's notes on the proposed Bitcoin upgrade (22 Dec 2026): https://bitcoinmagazine.com/news/anthropics-claude-publishes-notes
- CoinPedia via TradingView, the rally picked up after the notes were published: https://www.tradingview.com/news/coinpedia:78f10577b094b:0-crypto-market-rebounds-as-bitcoin-jumps-6-and-zcash-surges-30-what-s-driving-the-rally/
- Analytics Insight, Zcash's rise began at 19:53 UTC: https://www.analyticsinsight.net/cryptocurrency-analytics-insight/zcash-price-surged-19-as-bitcoin-recovers-whats-driving-the-rally
- Coin Metrics Community API, minute reference rates for Bitcoin and Zcash, 22 Dec: https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc,zec&metrics=ReferenceRateUSD&frequency=1m&start_time=2026-12-22T14:00:00Z&end_time=2026-12-23T01:00:00Z
- Polymarket, "what was found?" and "classical or quantum?" (rules and closing time): https://gamma-api.polymarket.com/events?slug=cloudflare-ceos-encryption-warning-what-was-found ; https://gamma-api.polymarket.com/events?slug=cloudflare-ceos-encryption-warning-classical-or-quantum
- PostQuantum.com, follow-ups to Zhang's paper (updated 22 Dec 2026): https://postquantum.com/security-pqc/ai-ecdlp-paper-pipeline/

Added 22 December (checks of OpenAI's proof; Kalshi's units):
- Quanta Magazine, OpenAI claims another Millennium Prize Problem (21 Dec 2026; formal proof independently verified, no detailed human review yet): https://www.quantamagazine.org/updates/transformation/openai-claims-another-millennium-prize-problem/
- UltraThink, what Sutherland's Lean checks covered and what they didn't: https://ultrathink.ai/news/openai-bsd-rank-manuscripts-sutherland-lean-checks (his own page, not read here: https://math.mit.edu/~drew/openai-bsd/)
- Scientific American, OpenAI solves million-dollar math problem (read only as a search excerpt): https://www.scientificamerican.com/article/openai-solves-million-dollar-math-problem-the-birch-and-swinnerton-dyer-conjecture/
- Kalshi, Birch and Swinnerton-Dyer market: rules, settlement sources and result: https://api.elections.kalshi.com/trade-api/v2/events/KXBIRCHSWINN-32?with_nested_markets=true
- Kalshi API documentation, `volume_fp` is "market volume in contracts": https://docs.kalshi.com/api-reference/historical/get-historical-markets.md

Added 21 December (OpenAI's Birch and Swinnerton-Dyer claim, 19–21 December data):
- The Next Web, OpenAI says its AI proved the Birch and Swinnerton-Dyer rank conjecture (20 Dec 2026): https://thenextweb.com/news/openai-birch-swinnerton-dyer-rank-conjecture-proof
- DEV Community, what the Lean checks show (Altman's post at 01:23 UTC; outside kernel checks): https://dev.to/mmontuori/openai-claims-a-proof-of-the-birch-and-swinnerton-dyer-rank-conjecture-what-the-lean-checks-11je
- Mad Robot, no outside verification; the prize's backer hasn't commented: https://madrobot.blog/2026/12/20/openai-birch-swinnerton-dyer-proof-claim/
- alphaXiv copy, naming source commit 82134501: https://www.alphaxiv.org/abs/2612.birch-and-swinnerton-dyer-rank-conjecture
- GitHub, openai/math pull request #10 and commits (times from the GitHub REST API): https://github.com/openai/math/pull/10 ; https://api.github.com/repos/openai/math/commits/82134501e62799757b9ca899d24403885c3dd1bf
- X, Dan Roberts (post ID 2134458685774876774, 01:19:41 UTC) and Sam Altman (2134459705598894566, 01:23:44 UTC): https://x.com/danintheory/status/2134458685774876774 ; https://x.com/sama/status/2134459705598894566
- Hacker News, first submission (00:59:15 UTC): https://news.ycombinator.com/item?id=50972208
- Kalshi markets and anonymous trade feed: https://kalshi.com/markets/kxbirchswinn ; https://kalshi.com/markets/kxaimillennium ; https://kalshi.com/markets/kxsatoshibtcyear ; https://api.elections.kalshi.com/trade-api/v2/markets/trades?ticker=KXBIRCHSWINN-32-27JAN01
- Polymarket, "Which math problems will be solved by end of 2027?": https://polymarket.com/event/which-math-problems-will-be-solved-by-end-of-2027
- FinancialMarkets.com, Polymarket clarified what a "Satoshi" label means while the market was disputed (6 Dec 2026): https://www.financialmarkets.com/article/polymarket-clarified-what-a-satoshi-label-means-while-its-biggest-market-was-dis
- Polymarket, Data API v1 to v2 migration (price history at /v2/prices-history): https://docs.polymarket.com/migrate/data-api-v1-to-v2.md

Added 19 December (exchange migrations and 16–18 December data):
- TokenPost, Coinbase begins moving Bitcoin cold storage to quantum-resistant addresses (16 Dec 2026, 06:57 ET): https://www.tokenpost.com/news/technology/76601
- The Currency Analytics, Coinbase's cold-wallet migration began 4 Dec, target 19 Jan 2027: https://thecurrencyanalytics.com/bitcoin/coinbase-bitcoin-cold-wallet-quantum-upgrade-314455
- The Block, Binance's post-quantum plan (17 Dec 2026, 14:08 ET): https://www.theblock.co/news/business/2026-12-17-binance-post-quantum-plan-infrastructure-upgrades-wallet-migration-10m-funding-456008
- Bitcoin Magazine via Louis Velazquez, Bitget's roadmap and Galaxy Research's estimate of Binance's 340,525 BTC move: https://www.louisvelazquez.com/bitget-unveils-post-quantum-roadmap-to-move-cold-storage-bitcoin-by-year-end/
- Bloomingbit, Bitget's one-time P2WPKH/P2WSH cold wallets (14 Dec 2026): https://en.bloomingbit.io/feed/news/126553
- Café Security Research, reading the December 2026 announcements (the UK NCSC's 3 Dec comments): https://research.cafesecurity.com/pqc/december-2026/

Added 17 December (12–16 December data and Zhang's paper):
- The Block, AI-generated research claims a new theoretical advance in breaking Bitcoin's cryptography (Zhang, dated 16 Dec 2026): https://www.theblock.co/news/ecosystems/2026-12-16-ai-generated-research-claims-new-theoretical-advance-in-breaking-cryptography-used-by-bitcoin-but-method-remains-impractical-455792
- Stock Analysis, OpenAI's model helps a Tsinghua researcher devise a theoretical attack: https://stockanalysis.com/news/openai-model-theoretical-attack-bitcoin-cryptography
- Cointelegraph, AI paper claims cryptographic advance, no immediate Bitcoin threat (submitted 15 Dec 2026): https://cointelegraph.com/news/ai-paper-cryptographic-advance-no-bitcoin-threat
- Bitfinex blog, why Bitcoin's developers are rethinking its cryptography (11 Dec 2026; the developers' 3 Dec statement and the reported cost estimate): https://blog.bitfinex.com/industry-news/why-bitcoins-developers-are-rethinking-its-cryptography/
- The Block, CryptoQuant: Bitcoin supply exposed to quantum risk drops by 919,000 BTC (15 Dec 2026, 09:01 ET): https://www.theblock.co/news/macro/2026-12-16-bitcoin-supply-exposed-to-quantum-risk-drops-cryptoquant-455839
- TokenPost, Coinbase's cryptography chief warns an elliptic-curve attack could spread beyond Bitcoin (15 Dec 2026, 11:40 ET): https://www.tokenpost.com/news/technology/75826
- Unusual Whales, Kalshi's Anthropic Millennium Prize odds (16 Dec 2026): https://unusualwhales.com/news/anthropic-millennium-prize-odds-fall-2026-12-16

Added 12 December (Upbit's migration and 10–12 December data):
- Cryptonews, Upbit moved its Bitcoin to new cold wallets, then warned about "quantum" scams (notice at 16:40 Seoul time, 10 Dec 2026): https://cryptonews.net/news/security/33884836/
- The BSCN Debrief, about 199,000 BTC into 12 new cold wallets (10 Dec 2026): https://paragraph.com/@bscnalpha/upbit-shifts-roughly-199000-btc-into-12-fresh-cold-wallets
- KuCoin News (Odaily), 24,000 BTC moved to a new cold wallet (10 Dec 2026): https://www.kucoin.com/news/flash/upbit-completes-btc-cold-wallet-migration-amid-cryptographic-environment-changes
- No Smoke Sport, consolidation into SegWit (P2WPKH) addresses (11 Dec 2026): https://nosmokesport.com/crypto-news/upbit-bitcoin-quantum-fears-cold-wallets/

Added 11 December (briefings and 8–10 December data):
- Nextgov/FCW, "Classified briefing prompts lawmakers to back faster shift to quantum-resistant encryption" (10 Dec 2026): https://www.nextgov.com/cybersecurity/2026/12/classified-briefing-prompts-lawmakers-back-faster-shift-quantum-resistant-encryption/417702/ (read via its republication at https://malware.news/t/classified-briefing-prompts-lawmakers-to-back-faster-shift-to-quantum-resistant-encryption/128172)
- House Homeland Security Committee, media advisory for the 10 December hearing (3 Dec 2026): https://homeland.house.gov/2026/12/03/media-advisory-ogles-announces-hearing-to-assess-us-resilience-against-ai-threats-encryption-risks-and-major-it-failures/
- ECC Status, timeline including the hearing time (10:00 ET, 10 Dec): https://eccstatus.com/news
- Startup Fortune, no AI-lab witnesses at the hearing (10 Dec 2026): https://startupfortune.com/house-panel-puts-ai-code-breaking-fears-that-hit-bitcoin-on-the-record-today/

Added 8 December (6–8 December data and the New York Times report):
- MLQ, Anthropic found an elliptic-curve weakness in October, sources say (citing the New York Times and Gizmodo): https://mlq.ai/news/anthropic-found-an-elliptic-curve-weakness-in-october-sources-say/
- AI Stock Wire, the NSA asked Anthropic and OpenAI to keep the work in small teams (citing the New York Times, 7 Dec 2026, 21:24 ET): https://aistockwire.com/blog/anthropic-ant-openai-elliptic-curve-cryptography-weakness-nsa-bitcoin-december-2026
- AI Chat Daily, earliest coverage found of the New York Times report (8 Dec 2026, 00:10 UTC): https://www.aichatdaily.com/ai-security/anthropic-found-elliptic-curve-weakness-october-openai-replicated
- SecurityWeek, browsers move away from P-256 (7 Dec 2026): https://www.securityweek.com/openai-anthropic-confirm-cryptographic-flaws-as-browsers-move-away-from-p-256/
- Help Net Security, Valsorda on 256-bit curves (7 Dec 2026): https://www.helpnetsecurity.com/2026/12/07/openai-anthropic-ai-models-cryptography-flaws/

Added 6 December (5 December data):
- Bruce Schneier, "NSA Urging Rapid Transition to Post-Quantum Cryptography", with updates (dated 3 Dec 2026): https://www.schneier.com/blog/archives/2026/12/nsa-urging-transition-to-post-quantum-cryptography.html ; first Hacker News submissions (item 50755705, 02:47:03 UTC on 4 Dec; item 50767100, titled with the P-256 claim, 21:25:29 UTC on 4 Dec): https://hn.algolia.com/api/v1/search?query=schneier%20NSA%20post-quantum&tags=story
- Coin Metrics Community API, Bitcoin minute reference rates, 4–5 Dec 2026: https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=ReferenceRateUSD&frequency=1m&start_time=2026-12-04T20:00:00Z&end_time=2026-12-05T04:00:00Z
- The Crypto Desk, Saturday 5 December 2026 (the after-hours fall, the Trump Media margin call): https://thecryptodesk.substack.com/p/the-crypto-desk-saturday-5-december
- Anthropic and OpenAI, joint statement on recent advances in cryptography (5 Dec 2026): https://www.anthropic.com/news/joint-statement-cryptography ; first Hacker News submission (item 50775641, 17:22:31 UTC): https://hn.algolia.com/api/v1/items/50775641
- BleepingComputer, Anthropic and OpenAI confirm flaws in cryptography securing the internet (5 Dec 2026): https://www.bleepingcomputer.com/news/security/anthropic-openai-confirm-flaws-in-cryptography-securing-the-internet/
- CASRAI, the joint statement and its link to the 2 December announcement (6 Dec 2026): https://casrai.org/news/anthropic-openai-ai-models-cryptography-weaknesses-joint-statement-2026
- Seoul Economic Daily, citing the Wall Street Journal on P-256 (6 Dec 2026): https://en.sedaily.com/world/2026/12/06/anthropic-openai-fast-track-quantum-safe-encryption-shift
- John D. Cook, speculation on an attack on 256-bit elliptic-curve keys (5 Dec 2026, 13:55 UTC): https://www.johndcook.com/blog/2026/12/05/dlp-attack/
- PANews, Arkham-tagged "Satoshi Nakamoto" wallet moves 50 BTC (18:28:29 Beijing time, 5 Dec 2026): https://panews.io/articles/01a245c8-11aa-7356-a919-2de83a588bee
- Cryptonews, Arkham: an early miner, not Satoshi, moved the coins (5 Dec 2026): https://cryptonews.net/news/bitcoin/33855260/

Added 5 December (3–4 December data):
- FXStreet, Bitcoin, Ethereum and XRP extend losses amid quantum fears, an AI-stock sell-off and a weak jobs report (4 Dec 2026): https://www.fxstreet.com/cryptocurrencies/news/crypto-today-bitcoin-ethereum-xrp-extend-losses-amid-lingering-quantum-fears-202612042337
- The PC Enthusiast, Bitcoin below US$45,000 and the reported US$42,000 low on Binance (4 Dec 2026): https://thepcenthusiast.com/bitcoin-crash-ai-quantum-computing-security/
- crypto.news, Bitfinex Alpha on why Bitcoin fell harder than Ether (4 Dec 2026): https://crypto.news/bitcoin-quantum-selloff-bitfinex
- Matthew Prince on X, "Assume anything that uses RSA or Elliptic Curve cryptography" (post ID 2128333858798186982, decoded to 03:41:49 UTC on 3 Dec): https://x.com/eastdakota/status/2128333858798186982
- Polymarket, "secp256k1 broken by…?" (rules; created 18:00 UTC on 3 Dec): https://gamma-api.polymarket.com/events?slug=secp256k1-broken-by
- Polymarket, "Cloudflare CEO's encryption warning: what was found?" and "classical or quantum?" (rules; created 15:25 and 17:44 UTC on 3 Dec): https://gamma-api.polymarket.com/events?slug=cloudflare-ceos-encryption-warning-what-was-found ; https://gamma-api.polymarket.com/events?slug=cloudflare-ceos-encryption-warning-classical-or-quantum
- SiGMA, the ACMA directs internet providers to block Polymarket (13 Aug 2025): https://sigma.world/?p=1040831

Added 5 December (timeline):
- Hacker News submissions via its search API: NSA advisory (item 50730738, 2 Dec 15:52:27 UTC), joint statement (item 50730897, 16:02:38), companies' statement (items 50740295 and 50740554, 3 Dec 03:19:43 and 03:58:00): https://hn.algolia.com/api/v1/search_by_date?query=NSA%20post-quantum&tags=story
- First dormant-coin transaction c123066c…7813efb: blockchain.com (first received 04:25:36 UTC) https://blockchain.info/rawtx/c123066c94dab16ce63f845ab05623b98543fa2a8882c013a6ee9c37e7813efb?format=json and mempool.space https://mempool.space/api/tx/c123066c94dab16ce63f845ab05623b98543fa2a8882c013a6ee9c37e7813efb
- MLQ, 13 Satoshi-era wallets and a 799 BTC wallet move (3 Dec 2026): https://mlq.ai/news/13-satoshi-era-bitcoin-wallets-wake-up-after-17-years-in-quantum-custody-upgrade/

Added 3 December (NSA statement and the all-curve test):
- The Hacker News, NSA urges immediate post-quantum migration; eight-company statement (3 Dec 2026): https://thehackernews.com/2026/12/nsa-urges-immediate-post-quantum.html
- OfficeChai, Prince's posts and Bitcoin's fall (3 Dec 2026): https://officechai.com/ai/bitcoin-drops-7-to-55000-as-warnings-over-elliptic-curve-cryptography-spook-markets/
- Yahoo News, Adam Back on the advisory's 2016 curve list: https://www.yahoo.com/news/us/articles/adam-back-says-nsa-post-004715966.html
- Crypto Briefing, dormant-wallet moves and liquidations (3 Dec 2026): https://cryptobriefing.com/bitcoin-slides-nsa-quantum-warning/

Added 3 December (US statement and dormant-coin moves):
- Unite.AI, US agencies urge faster post-quantum migration after AI discoveries (2 Dec 2026): https://www.unite.ai/us-agencies-urge-faster-post-quantum-migration-after-ai-discoveries/
- Technology.org, joint statement: "do not present an immediate and widespread threat" (3 Dec 2026): https://www.technology.org/2026/12/03/nsa-ai-discoveries-encryption-threat-post-quantum-cisa-joint-statement/
- Vibe Math Lab, the ONCD/NSA/CISA statement and the NSA release title (2 Dec 2026): https://vibemathlab.com/news/oncd-nsa-cisa-joint-statement-si-cryptography-2026-12
- MACCUS, NSA advisory contents and Valsorda's reading (3 Dec 2026): https://maccus.fr/en/nsa-post-quantum-cryptography/
- dev.ua, the statement and Bitcoin's elliptic curves (3 Dec 2026): https://dev.ua/en/news/quant-1796282131
- CoinDesk, four "Satoshi-era" wallets move 50 BTC each (3 Dec 2026): https://www.coindesk.com/markets/2026/12/03/four-satoshi-era-wallets-move-50-btc-each-after-nearly-17-years
- Crypto Briefing via TradingView, the four wallets' transfers (3 Dec 2026): https://www.tradingview.com/news/cryptobriefing:3859aba94094b:0-four-dormant-bitcoin-wallets-move-200-btc-after-nearly-17-years/
- Crypto Times, a 2009 miner moves 300 BTC out of P2PK outputs (3 Dec 2026): https://www.cryptotimes.io/2026/12/03/satoshi-era-miner-moves-300-bitcoin-out-of-p2pk-outputs-amid-urgent-ai-threat/
- Cointribune, Fireblocks' Post-Quantum Bitcoin white paper (2 Dec 2026): https://www.cointribune.com/en/16-years-later-satoshis-emergency-bitcoin-plan-guides-the-quantum-response/
- Polymarket, "Will Satoshi move any Bitcoin in 2026?" hourly prices: https://clob.polymarket.com/prices-history?market=112007327373263623178671509828927834172092799802464528122988153704237637965568&interval=1w&fidelity=60

Added 1 December (CIRG's first statement):
- Archyde, CIRG's first assessment of Anthropic's findings (1 Dec 2026): https://www.archyde.com/anthropic-quantum-algorithm-targets-module-lattice-post-quantum-cryptography-cirg-finds/
- Daily News Egypt, CIRG: the attack needs "vastly more computation" than known attacks (1 Dec 2026): https://africa.dailynewsegypt.com/anthropic-post-quantum-encryption/
- CASRAI, CIRG's initial assessment and its advice on post-quantum migration (1 Dec 2026): https://casrai.org/news/anthropic-post-quantum-lattice-cryptography-research-nist-standards-2026
- Polymarket, "Will the CIRG publish a statement by…?" (rules and resolution at 00:53 UTC, 1 Dec): https://gamma-api.polymarket.com/events?slug=will-the-cirg-publish-a-statement-by

Added 1 December (prediction markets; prices from the free APIs, read 1 Dec):
- Polymarket, "Will RSA-2048 be factored by…?" (listing and hourly prices): https://gamma-api.polymarket.com/public-search?q=RSA-2048 ; https://clob.polymarket.com/prices-history?market=31022269390932826634776809361409423710274791434869412655039673125843199729884&interval=max&fidelity=60
- Polymarket, "Will Satoshi move any Bitcoin in 2026?" (listing, rules and daily prices): https://gamma-api.polymarket.com/public-search?q=satoshi%20move&limit_per_type=5 ; https://clob.polymarket.com/prices-history?market=112007327373263623178671509828927834172092799802464528122988153704237637965568&interval=max&fidelity=1440
- Polymarket, "Quantum breaks Bitcoin by…?" (listing and rules): https://gamma-api.polymarket.com/events?slug=quantum-breaks-bitcoin-by
- Polymarket, "Which math problems will AI solve in 2026?" (P vs NP and Riemann rules and prices): https://gamma-api.polymarket.com/events?slug=which-math-problems-will-ai-solve-in-2026
- Polymarket, "Anthropic announces a Millennium Prize solution by Dec 31" (12-hourly prices): https://clob.polymarket.com/prices-history?market=55016587865309903852389968289633294208829964926943380554880112548796654808601&interval=max&fidelity=720
- Polymarket, "Which Millennium Prize Problem will AI solve next?" (market notes on Alpöge's 20 Nov claim): https://polymarket.com/event/which-millennium-prize-problem-will-ai-solve-next
- Unusual Whales, Anthropic Millennium Prize odds fall to 42% (28 Nov 2026): https://unusualwhales.com/news/anthropic-millennium-prize-solution-odds-fall-2026-11-28
- Kalshi, KXQUANTUM markets and daily candlesticks: https://api.elections.kalshi.com/trade-api/v2/markets?series_ticker=KXQUANTUM ; https://kalshi.com/markets/kxquantum/quantum/kxquantum

Added 1 December (the Anthropic result):
- Anthropic, "Galactic quasi-polynomial quantum algorithms for integral and module lattices" (30 Nov 2026): https://raw.githubusercontent.com/anthropics/formal-math/main/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf
- AI Weekly, Anthropic's quantum lattice attack lands, but at "galactic" scale: https://aiweekly.co/alerts/anthropics-quantum-lattice-attack-lands-but-at-galactic-scale
- SteamDB AI news, release on GitHub and X announcement at 23:01 UTC: https://steamdb.com/en/ai/anthropic-lattice-quantum-algorithm
- Scott Aaronson, "Now It Can Be Told" (30 Nov 2026): https://scottaaronson.blog/?p=10405
- The Next Web, citing Reuters: Anthropic plans post-quantum encryption announcement (30 Nov 2026): https://thenextweb.com/news/anthropic-post-quantum-encryption-announcement
- Gizmodo, Hoskinson's and Kobeissi's hashes and Debono's title: https://gizmodo.com/top-cryptographers-form-emergency-group-in-case-ai-breaks-the-internet-2000846932
- The Block, Kobeissi: result doesn't appear to affect Bitcoin or Ethereum (30 Nov 2026): https://www.theblock.co/news/ecosystems/2026-11-30-cryptographer-says-forthcoming-anthropic-result-does-not-appear-to-affect-bitcoin-or-ethereum-448079
- FourWeekMBA, hash timings (Hoskinson 01:45 UTC, Debono 12:10 UTC): https://fourweekmba.com/ai-cryptographer-anthropics-result-is-significant-not-rsa/
- FourWeekMBA, Guardian report that it affects ML-KEM: https://fourweekmba.com/ai-guardian-anthropics-result-affects-ml-kem-needs-quantum/
- Crypto Times, Hoskinson rejects Buterin's lattice warning (9–10 Oct 2026): https://www.cryptotimes.io/2026/10/10/hoskinson-pushes-back-on-buterins-lattice-cryptography-concerns/

Added 1 December (Google results):
- Let's Data Science, DeepMind finds faster attacks on legacy RSA-1024 (6 Nov 2026): https://letsdatascience.com/news/google-deepmind-ai-agents-find-faster-attacks-on-legacy-rsa-5d679013
- R&D World, Google's Cogentic factoring paper (25 Nov 2026): https://www.rdworldonline.com/google-cogentic-ai-integer-factoring-bounds-lean-proofs/
- GetAIBook, the six Cogentic papers, verification status and RSA implications: https://getaibook.com/news/google-cogentic-six-papers-unconditional-factoring-lean/

Added 30 November (November rumours):
- Lattice Frontier Workshop programme and commit history: https://github.com/zkpstandard/latticefrontier (site: latticefrontier.org)
- Cellcog, record of the workshop commit and Curran's post: https://cellcog.ai/blog/anthropic-cryptography-rumor/
- Hugging News, Vaikuntanathan's remarks: https://huggingnews.com/ai/private-mit-workshop-links-anthropic-cryptanalysis-claims-to-new-encrypt-a616eab8
- Cryptography Incident Review Group: https://cirg.org/
- CoinDesk, cryptographers form review group (29 Nov 2026): https://www.coindesk.com/tech/2026/11/29/top-cryptographers-form-review-group-as-rumors-swirl-over-ai-breakthroughs-in-encryption
- ZeroHedge, Steve Weis's post and clarification: https://www.zerohedge.com/ai/cryptographys-biggest-names-assemble-code-break-response-team-cryptic-anthropic-post-sparks
- Scott Aaronson, Shtetl-Optimized (posts of 24–27 Nov 2026): https://scottaaronson.blog/ ; "HOLY SHIT ×4": https://scottaaronson.blog/?p=10379
- The Next Web, Aaronson says AI labs hold cryptography "bombshells": https://thenextweb.com/news/scott-aaronson-ai-labs-cryptography-rsa-rumours
- Bitcoin World, Thorn's rumour timeline to The Guardian: https://bitcoinworld.co.in/ai-bitcoin-encryption-rumour-timeline/
- PANews, Galaxy Research traces the rumour chain (30 Nov 2026): https://panews.io/articles/01a22b7f-f35f-76cf-aee7-076c35d06055
- KuCoin/Odaily, Thorn: Ring-LWE rumour on 20 Nov: https://www.kucoin.com/news/flash/galaxy-research-chief-investigates-ai-breaks-cryptography-rumor-chain

Added 30 November (public timeline):
- Cointelegraph, Buterin: Hegotá could be Ethereum's last "normal" fork (28 Sep 2026): https://cointelegraph.com/news/vitalik-hegota-ethereum-last-normal-fork
- The Block, Buterin maps Ethereum's path to 2030 (27 Sep 2026): https://theblock.co/news/ecosystems/2026-09-27-its-really-not-just-a-blockchain-anymore-vitalik-buterin-maps-ethereums-path-to-2030-416953
- The Next Web, OpenAI maths advisory group (23 Sep 2026): https://thenextweb.com/news/openai-maths-advisory-group-100-open-problems
- Wikipedia, OpenAI bulk release of mathematical papers: https://en.wikipedia.org/wiki/OpenAI_bulk_release_of_mathematical_papers
- IonQ, blueprint for breaking 256-bit elliptic-curve signatures (8 Sep 2026): https://www.ionq.com/news/ionq-publishes-worlds-first-fully-compiled-end-to-end-blueprint-for-breaking-256-bit-elliptic-curve-signatures
- Startup Fortune, EU regulators' quantum warning (24 Sep 2026): https://startupfortune.com/eu-regulators-warn-quantum-computers-could-already-be-cracking-bitcoin/
- The Crypto Desk, Monday 28 September 2026 (QNT rally): https://thecryptodesk.substack.com/p/the-crypto-desk-monday-28-september
- Asymmetric Jump, "Quantus Ran 140% on One Exchange": https://asymmetricjump.substack.com/p/quantus-ran-140-on-one-exchange
- Phemex, Quantus (QTC) rise of 462% in five days: https://phemex.com/academy/what-is-quantus-qtc-post-quantum-coin
- Phemex, QRL early-October rise and Quantus trending: https://phemex.com/academy/what-is-qrl-crypto
- Castle Labs, "The Post-Quantum Trade": https://research.castlelabs.io/p/citrini-portfolio-ambire-wallet-on
- Yahoo Finance, crypto prices on 2 October 2026: https://finance.yahoo.com/personal-finance/investing/article/bitcoin-and-ethereum-prices-today-friday-october-2-2026-crypto-prices-surging-ahead-of-september-jobs-report-112959413.html
- Interesting Engineering / Let's Data Science, OpenAI's 722 manuscripts (6 Oct 2026): https://letsdatascience.com/news/openai-publishes-722-ai-mathematics-manuscripts-1dca1406
- Crypto Briefing, Drake post time (7 Oct 2026, 14:14 UTC): https://cryptobriefing.com/justin-drake-bunker-mode-ai-ecdsa/

Original sources:

- Anthropic, "Discovering cryptographic weaknesses with Claude" (28 July 2026): https://www.anthropic.com/research/discovering-cryptographic-weaknesses
- Physics World, new findings shortening the road to cryptographically relevant quantum computers: https://physicsworld.com/a/new-findings-shorten-the-road-to-cryptographically-relevant-quantum-computers/
- "Bunker mode" overview (IQ.wiki): https://iq.wiki/crypto-bunker-mode
- Forklog, experts on the bunker-mode proposal: https://forklog.com/en/news/experts-criticize-justin-drakes-call-to-move-bitcoin-to-new-addresses-over-ai-risk
- Glassnode, "Measuring Bitcoin's Quantum-Exposed Supply": https://insights.glassnode.com/measuring-bitcoins-quantum-exposed-supply/
- Chainstack, Zcash pools, Ironwood and zcashd end-of-life: https://chainstack.com/what-is-zcash/amp/
- Google Quantum AI, cryptocurrency whitepaper (post-quantum blockchains): https://quantumai.google/static/site-assets/downloads/cryptocurrency-whitepaper.pdf
- CCN, QRL jump after Google's quantum research (31 March 2026): https://www.ccn.com/analysis/crypto/qrl-crypto-price-prediction-google-quantum-computing-crack-bitcoin-eth/
- Crypto.news, QRL and Zcash surge on quantum fears (21 May 2026): https://crypto.news/privacy-coins-zcash-and-qrl-surge-on-quantum-fears/
- Phemex, QRL's early-October 2026 rise: https://phemex.com/academy/what-is-qrl-crypto
- Phemex, quantum-resistant tokens (Quantus, Starknet): https://phemex.com/academy/quantum-resistant-crypto-tokens
- Starknet rally on quantum-security plans (October 2026): https://usethebitcoin.com/news/starknet-price-surge-layer-1-quantum-security/
- Glassnode altcoin-season signal (21 September 2026), via Forklog: https://forklog.com/en/glassnode-detects-onset-of-altcoin-season/
- The Block, Bitcoin flash crash (5 February 2026): https://www.theblock.co/post/388759/bitcoin-sees-flash-crash-60000
- Coin Metrics Community data: https://docs.coinmetrics.io/packages/coin-metrics-community-data
- CoinGecko keyless public API: https://docs.coingecko.com/docs/keyless-public-api
