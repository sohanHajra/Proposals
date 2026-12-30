<div align="center">

# Proposals

**Research questions, each taken from a one page proposal to running code.**
I write the hypotheses down before I look at any test results. Dead ends stay in the log, and a null result gets published like any other.

*Sohan Hajra · UIUC B.S. Mathematics & Computer Science · [sohanhajra.com](https://sohanhajra.com)*

[![claimcheck](https://github.com/sohanHajra/Proposals/actions/workflows/claimcheck.yml/badge.svg)](https://github.com/sohanHajra/Proposals/actions/workflows/claimcheck.yml)

</div>

*Updated 2026-12-03. I rewrote the headlines below after rereading them against the results, so they say no more than the results files do.*

## The proposals

| # | Proposal | The question | Status | Headline |
|---|---|---|---|---|
| 01 | [From Signal to Fill](01-signal-to-fill/) | When market conditions are the same, does extra delay between decision and order outcome cost price or fills? | 🟢 Released 2026-11-22 | A taker acting on book imbalance loses roughly half to three quarters of a bp by 500 ms, an upper end since my replay has no race. It wasn't a registered primary test. The primary tests used random decisions, which can't show a cost by design, so their nulls only work as a negative control. I caught that before any test day but after registering, and should have seen it sooner |
| 01.b | [Signal Cost Confirm](01b-signal-cost-confirm/) | Do the two leads from 01 hold on twelve held out days, with the rules written before I had the files? | 🟢 Released 2026-11-25, revisited 2026-11-26 | C1 holds on all twelve days. It is the cost of waiting on a signal that already predicts the move, not a liquidity effect and not a trading edge. C2 holds only among the passive orders I kept, and flips sign on most days if I keep them all. The days predate the rules, so this is a held out check, not a forward test. The forward test of C1 is [01.c](01c-signal-cost-forward/) |
| 01.c | [Signal Cost Forward](01c-signal-cost-forward/) | Does C1 from 01.b hold on market days that hadn't happened when I wrote the rules? | 🟡 Preregistered and locked 2026-12-07, first test day 2026-12-09 | Eight Wednesdays from December 2026 to February 2027, each bought after the day closes, with the same code and threshold as 01.b. No results yet |
| 02 | [Cost of Latency Curve](02-cost-of-latency-curve/) | Does the cost of latency on real order books fall on one curve against the price move over the delay divided by the spread, as Moallemi and Sağlam (2013) predict? | 🟡 In progress | Feasibility check and literature review done. Hundreds of crypto perpetuals sit in the range the theory covers, but mostly thin books, so equities are planned. The model holds up inside its own assumptions, checked by rederivation and simulation. The replay engine is built and passes its recovery test on simulated books. Next is the runner for real days, then the preregistration |

<details>
<summary><b>01 · From Signal to Fill</b> · what I believed, what I tried, what broke, what I believe now</summary>

**What I believed:** Latency costs takers through price drift and costs makers through lost queue position.

**What I tried:** I turned the proposal into two arms. One replays the *same* decision moment at controlled delays on public Binance BTCUSDT data, and the other reads real order lifecycles from Nasdaq LOBSTER samples.

**What broke:** LOBSTER's main site serves an HTML shell where sample zips used to be. A 2025 live trading study on Binance and Bybit turned out to be close to my first research question, so I narrowed what I claim is new. And my primary tests used random decisions, which can't show a cost of delay by design.

**What I believe now:** I thought the passive side would be where delay costs most, since BTCUSDT's spread is one tick almost all the time and queue position should matter. On random decisions neither side shows a cost, but that only tells me the replay doesn't invent one, so it doesn't settle the question. The cost that does show up is a taker acting on book imbalance, roughly half to three quarters of a bp by 500<!--nc--> ms on every day I ran. That is the cost of waiting on a signal that already predicts the move, and it is an upper end because my replay has no race for the touch. The [report](01-signal-to-fill/FINAL_REPORT.md) has the numbers and the full history is in the [lab notebook](01-signal-to-fill/LAB_NOTEBOOK.md).

</details>

## How each proposal is run

```mermaid
flowchart LR
    A[One page proposal] --> B[Literature review<br/>what published work already shows]
    B --> C[Preregistration<br/>hypotheses, metrics, pass/fail<br/>committed before test data]
    C --> D[Dev data<br/>build and debug]
    D --> E[Locked test data<br/>run once]
    E --> F{Result}
    F -->|holds on held out days| G[Finding<br/>plus what it does not prove]
    F -->|does not hold| H[Null result<br/>published as is]
    D -.dead ends, revisions.-> L[(Lab notebook)]
    E -.-> L
```

<details>
<summary><b>Rules I hold this repo to</b></summary>

- Every number comes from code in the repo, with pinned package versions and fixed seeds. Test days rerun one at a time with their own command, as each proposal's README explains. Raw market data isn't in the repo. Each proposal's README says where to download or buy it.
- Test data stays locked until the preregistration is committed. In 01 the download script refuses to fetch it before then. In 01.b I bought the files after the rules were committed and committed their checksums before copying any in. That shows when the files reached me, not when the market days happened.
- No claim before checks on held out days, trading costs and a few alternative specifications.
- Every result number in a proposal's notes carries a hidden tag pointing to the field in the results file it came from. [claimcheck](claimcheck/) fails when a number in the prose and its file disagree. It also checks that every source says how deeply I read it, and that the preregistration comes before any test day result in the git history. It runs with `make verify` in a proposal folder and on every push. It's a consistency check between the notes and the results files, nothing more. It trusts the commit order git shows and the reading depth I wrote down myself, and it can't tell whether a result is right. New proposals use it from the start, following [this guide](claimcheck/ADOPTING.md).
- Each proposal keeps a [log of my own rereads](01-signal-to-fill/INTEGRITY_LOG.md), with what I found and what I fixed.

</details>

## License and citing

The code (claimcheck, scripts and each proposal's code) is under the [MIT License](LICENSE). The writing, notes, figures and results are under [CC BY 4.0](LICENSE-CC-BY-4.0), so you can reuse them as long as you credit me. To cite this work, use the Cite this repository button or [CITATION.cff](CITATION.cff).
