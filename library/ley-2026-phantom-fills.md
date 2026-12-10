# Ley (2026), Phantom Fills

## Citation
Chintey Ley (2026). *Phantom Fills: Own Order Evidence on Replay Bias in Short Horizon Prediction Markets*. Working paper, November 2026, Zenodo preprint, version 1, published 23 November 2026. [doi:10.5281/zenodo.24467233](https://doi.org/10.5281/zenodo.24467233) (all versions under [doi:10.5281/zenodo.24467232](https://doi.org/10.5281/zenodo.24467232)). CC BY 4.0. The author is an independent researcher in Phnom Penh.

A working paper, not peer reviewed as far as I know. Page numbers are those of the six page PDF on Zenodo (MD5 `3a66b2f3c148446f9ebf77b4f9a6a33c`).

## Reading depth
I read the whole paper on 2026-12-09, tables, declarations and the online appendix on analysis plans included. The order data aren't public (p. 5), so I haven't checked any number. Day clustered intervals are mentioned on p. 2 but not printed, and I haven't seen them.

## Core idea
A backtest credits a taker with a fill when the recorded book shows a fillable ask. The author sent small real fill and kill buys on Polymarket's five minute crypto Up/Down markets, where every contract settles at 1 or 0 within minutes. So an order the exchange killed still has a known value, and the paper can ask whether the fills a replay credits but the venue refused were the ones that would have paid (Section 1, p. 1).

## Setting and data
- Seven crypto assets, five minute contracts resolved on a 60 s Chainlink time weighted price. Taker fee 0.07p(1 − p) per share. Taker orders are held 50 ms before matching from 17 August 2026 and 150 ms from 4 September 2026 (Section 2, p. 2).
- Orders sent from a laptop until 7 September, then cloud servers, all in Dublin from 16 September. Median notional $3.95 and median logged submission time 231 ms in the development sample, $2.70 and 362 ms in the holdout (p. 2).
- Development sample, labelled exploratory. 3,883 live buys from 30 August to 8 October 2026, of which 2,405 filled at least partly, 656 were killed by the exchange and 822 were stopped before sending by the trader's own REST book check (p. 2). The twelve candidate replay rules were fixed before any comparison, but the price bands and the statistic were chosen after.
- Holdout. 1,555 buys from 9 October to 19 November 2026 (786 filled, 567 killed, 202 stopped). The hypotheses, statistic and decision rule were written before the orders were joined to the book or outcomes, after seeing per lane status counts, and committed after the join (p. 2, Online Appendix p. 6). The author says that timing can't be verified from the repository alone (p. 6). The holdout's 0.25 to 0.85 orders cover 380 windows over seven days, mostly one momentum lane on three days (p. 2).

## Method
- Replay rule A(d) credits a fill if, d ms after the decision, the latest book row shows an ask at or below the limit with at least five shares. A(500) was the author's own shadow scoring rule. Only A(0) uses information available at the decision. Later reads can come after the real order matched, so the order can change what the rule sees (Section 3, p. 2).
- Main statistic is the win rate of killed orders minus that of filled orders, among credited orders that reached the exchange. Stopped orders are left out (p. 2).
- P&L is one share per order, valued at settlement after the fee, filled at the replayed ask in the replay and the real price in reality, misses earning zero (p. 2).
- Intervals are 95% window cluster bootstraps with 10,000 draws (p. 2).
- The paper says the trading system, recorder, analysis code and both analysis plans were drafted by coding tools under the author's direction (pp. 2 to 3), and the author traded these markets with personal funds in the sample period (p. 5).

## Main results
- At asks 0.25 to 0.85, credited orders the exchange killed won 27 of 32 against 51 of 107 for fills in development, a gap of +36.7 pp [+20.6, +51.3]. Holdout 70 of 96 against 28 of 54, +21.1 pp [+5.0, +36.7] (Table 1, p. 3). Above 0.95 the gap is about zero.
- Across delays in the 0.25 to 0.85 band, the development gap stays near +29 to +37 pp from A(0) to A(2000). The holdout gap is +6.4 pp at A(0), +21.1 at A(500), +17.6 at A(1000) and −20.4 at A(2000), and only A(500) has an interval above zero (Table 2, p. 3). The A(500) holdout passes its plan's 90% test (+7.7 to +34.4) but stratified by lane or day the 95% interval reaches zero (p. 4).
- Replay minus real P&L per credited order, in cents. Development +5.8 at A(0), +4.4 at A(500), +4.6 at A(2000). Holdout +8.0, +12.6 and −7.1 [−14.6, +0.2] (Table 3, p. 3). The text gives 3.9 to 12.6 cents for delays up to 1 s (p. 4). Table 3 has no 250 ms or 1 s row, so I can't place the 3.9 end.
- Missed orders' replay P&L beat fills' real P&L by 27 to 32 cents in development at every delay shown, and by 24 cents in the holdout at A(500). Elsewhere in the holdout that interval includes zero (Table 3, p. 3, p. 4). The author reads this contrast as the evidence of selection.
- Up to 500 ms, fill price and fee errors add at most 0.23 cents, so the gap is almost all orders credited that didn't fill. At development A(2000), drift after the decision adds 2.7 of the 4.6 cents (p. 4).
- The window clustered intervals exclude zero at A(0) and A(500) in both samples, but the development day clustered ones don't (p. 4).

## Limits (theirs)
- One operator, small orders, one venue. The paper identifies a bias in replay, not its size for other traders (Section 5, p. 4).
- Lane, host and period overlap in development, and its bands were picked after seeing it (p. 4).
- The 50 ms and 150 ms hold regimes can't be compared, since only 4 sent mid band orders come before 4 September (p. 4).
- The data don't separate mechanisms. Other takers may reach the ask first, or makers may cancel during the 150 ms hold (Section 1, p. 1). The recorded book can be up to 5 s stale (p. 1).
- The 0.85 to 0.95 hypothesis couldn't be tested (p. 4).

## What it means for my work (my own inference)
- It is own order evidence for the gap 01 names but can't measure. My taker in 01 is a lookup of the book at decision time plus the delay, with no race (01 README, Limits). Ley finds that a lookup replay credits fills the venue refuses, and the refused orders are the ones that would have paid. That agrees in direction with my reading that 01's signal ΔS is an upper end because the 1 ms baseline is too kind. It says nothing about size on Binance, since the payoff, fee, order size and the 150 ms hold are all different.
- The error isn't flat in the delay. In Ley's holdout it grows from 0 to 500 ms and turns negative at 2 s. 01's result is a difference across delays, ΔS(500 ms) against 1 ms, and I shouldn't assume a missing race cancels in that difference. If the race bias is largest at the short end, the difference is too big. If it grows with delay, it could go the other way. A hypothesis, not a result.
- Ley's A(d) reads the book after a real order was sent, so the order can change what the rule sees. My orders are virtual and never touch the book, so that contamination can't arise in 01, but neither can anything else Ley sees.
- Ley's conclusion is that a replay haircut has to be calibrated on owned fills at the delay actually used (Section 6, p. 4). 01 has no owned fills. The broker paper account measured latency only. The race rule in 01.b and 01.c is a sensitivity, not a calibration. Closing this would take small real IOC orders on Binance, which costs money and is a separate decision.
- Their killed versus filled split looks like the passive side of 03 (adverse selection) turned around for takers. Worth keeping for 03, not more than that now.

## Used in
- [01-signal-to-fill](../01-signal-to-fill/). Bears on the no race limit and on reading signal ΔS as an upper end. Nothing in 01 changed.

## Open questions
- What the day clustered intervals look like, and whether the 3.9 cent end is the A(250) or the A(1000) row. Both are with the analysis output, which is available on request (p. 5).
- Does the shape of error against delay hold on a continuous order book with no taker hold, like Binance USDT-M?

## Related notes
- [Albers et al. (2025)](albers-cucuringu-howison-shestopaloff-2025-good-bad-latency.md), which Ley calls the closest evidence (p. 1).
- [Aquilina, Budish & O'Neill (2022)](aquilina-budish-oneill-2022-hft-arms-race.md), race losers from failed IOC orders.
- [Baldauf & Mollner (2020)](baldauf-mollner-2020-hft-market-performance.md), cited for the maker protection a speed bump gives.
- [Budish, Cramton & Shim (2015)](budish-cramton-shim-2015-hft-arms-race.md).
