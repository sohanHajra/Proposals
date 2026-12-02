# 02 Lab notebook

## 2026-11-28 (Sat) · Step 0, is there a range of r to test?

- **Why:** Moallemi and Sağlam's closed form needs r = σ√Δt/δ below about 0.40<!--nc-->. In 01, BTCUSDT's spread was one tick almost all the time, so I expected Bitcoin to be far outside it. Before planning anything I wanted to know whether any crypto perpetuals sit inside.
- **Rules first:** I wrote the measures and the pass rule at 11:58 CST, before reading any data ([rules](step0/SPEC.md)). At least 15<!--nc--> active symbols below 0.40<!--nc--> at every delay from 1<!--nc--> to 500<!--nc--> ms, with r spanning a factor of 10<!--nc--> or more.
- **Universe:** Every Binance USDT perpetual Tardis lists across 2026-11-01, 758<!--c:s0.sun.universe--> of them. Two files were empty. 610<!--c:s0.sun.usable--> had enough updates to count.
- **One thing to say plainly:** I ran ETHUSDT and 1000PEPEUSDT first to check the code worked. That was after the rules were written, with the same code, and they are part of the run. It did show me early that ETH is already past 0.40<!--nc--> at 10<!--nc--> ms.
- **Result, Sunday:** passes. 463<!--c:s0.sun.below_all--> symbols below 0.40<!--nc--> at every delay, r spanning 671<!--c:s0.sun.span--> times. The 5<!--nc--> minute volatility check and the direct check of mid moves agree closely. Median r at 100<!--nc--> ms is 0.09<!--c:s0.sun.median100-->.
- **Bitcoin:** r of 7.7<!--c:s0.sun.btc100--> at 100<!--nc--> ms and 17.3<!--c:s0.sun.btc500--> at 500<!--nc--> ms. Only under about a millisecond is it inside the range.
- **Surprise:** I expected crypto to be mostly outside the range. Most perpetuals are inside, but they're the thin ones. Of the 63<!--c:s0.sun.busy.symbols--> busiest, 23<!--c:s0.sun.busy.below_100ms--> are below 0.40<!--nc--> at 100<!--nc--> ms and 10<!--c:s0.sun.busy.below_500ms--> at 500<!--nc--> ms.
- **Weekday recheck:** 2026-11-01 was a Sunday, and quiet days lower volatility and so r. At 12:15 CST, before opening it, I added 2026-10-01, a Thursday, with the same code and thresholds. It passes too. 464<!--c:s0.thu.below_all--> of 692<!--c:s0.thu.usable--> active symbols are below 0.40<!--nc--> at every delay, spanning 490<!--c:s0.thu.span--> times, and median r at 100<!--nc--> ms is 0.11<!--c:s0.thu.median100-->. Weekday volatility roughly doubles r for the big names. Bitcoin is at 17.0<!--c:s0.thu.btc100--> at 100<!--nc--> ms and 38.1<!--c:s0.thu.btc500--> at 500<!--nc--> ms. Of the 154<!--c:s0.thu.busy.symbols--> busiest, 68<!--c:s0.thu.busy.below_100ms--> are below 0.40<!--nc--> at 100<!--nc--> ms and 20<!--c:s0.thu.busy.below_500ms--> at 500<!--nc--> ms.
- **What I take from it:** crypto alone is enough to run the test but not to settle it. Low r and thin books go together, so a curve could reflect liquidity rather than r. Equities break that link, so 02 will add Nasdaq full depth data with a written rule for which stocks.
- **Code:** I tidied the script before committing it (paths, names, comments). To check nothing changed, I reran ETHUSDT and 1000PEPEUSDT for 2026-11-01 with the committed version and every number matched the original run.
- *Limits and gaps*
  - *Missing:* whether latency costs are measurable on thin books; any venue but Binance; any check of tick sizes against contract specs.
  - *Fell short:* the rules were committed after the runs, so the order rests on my word and these timestamps.
  - *More resources:* Nasdaq full depth data. One day across every Nasdaq stock is priced at about 90<!--nc--> dollars, more than a single free credit, so the stock rule has to come first.

## 2026-11-28 (Sat, evening) · reading and data, before the preregistration

- **Who has tested this:** I went through every paper I could find that cites Moallemi and Sağlam, across three citation databases. None tests their closed form on order book data, replays their trader, or checks how cost scales with delay against the spread. So for now the claim is that no direct test turned up in my search, not that none exists. Google Scholar's list and Garvey (2012), the one other paper framed as an empirical cost of latency, are still to come.
- **Read in full and added to the library:** Stoikov and Waeber (2016) with Stoikov's talk, Baron, Brogaard, Hagströmer and Kirilenko (2019), Gao and Wang (2020) and Ende, Uhle and Weber (2011). Gao and Wang's appendix is the closest precedent for how I plan to replay orders through a real Nasdaq book. Their filter on orders whose price moved during the delay is one I won't copy, since that's where this cost lives.
- **Equity data:** Nasdaq full depth from Databento, inside a one month window, with the stocks drawn by a written rule. The raw files stay off GitHub under the data licence.
- **Next:** finish the preregistration, commit it, then fetch data.
- *Limits and gaps*
  - *Missing:* Garvey (2012). Google Scholar's citation list.
  - *Fell short:* some citing papers were screened on title and abstract only.

## 2026-11-29 (Sun) · the one page proposal

- **What:** Wrote the one page [proposal](PROPOSAL.md) for 02, in the same format as 01's.
- **Order of events:** My usual order is proposal first, then reading, then the preregistration. This time Step 0 came before the proposal. I ran it as an exploratory check to see whether the question could be asked at all, and the proposal was written afterwards with that result in hand. Step 0 computed no latency cost, so it doesn't touch what 02 will test.
- *Limits and gaps*
  - *Fell short:* the proposal was not written before the first look at data, as the diagram on the front page says it should be.

## 2026-12-01 (Tue) · six more papers, then a second look and two appendices

- **What:** Read Garvey and Wu (2010), Ding, Hanna and Hendershott (2014), Le, Le, Liu and Fong (2020), Manahov (2026) and Virgilio (2018), and the published QJE version of Aquilina, Budish and O'Neill. Each has a note in the [library](../library/README.md).
- **Second look:** In the evening I went back over every figure and every table in the six, cell by cell, and the QJE tables number by number against the working paper. Nothing in the notes needed correcting. Three small slips in Ding et al.'s online appendix were added to that note.
- **Appendices:** Read the QJE online appendix for Aquilina, Budish and O'Neill. Its numbers are the working paper's, so nothing changes. Read Manahov's online appendix, where every main text result sits. Several numbers in the text don't match the tables (November arbitrage count, the arbitrage window, the HFT execution probability, the order to trade ratios), and some tables can't be right as printed (correlations above 1, R² and F that don't fit together).
- **For 02:** None of the six tests the Moallemi and Sağlam closed form, so "no direct test found in my search" stands. New from Aquilina Table VIII, FTSE 250 races lose money on average at 1 ms (−0.26 bp) and turn positive by 10 ms. One line added to the limits, that exchange delay grows with traffic (Virgilio).
- **Later, the Le et al. companion:** Read Le, Le, Liu and Fong (2019) in Annals of Operations Research, all 35 pages and every table ([note](../library/le-le-liu-fong-2019-multiple-spell-order-placement.md)). It doesn't touch the Moallemi and Sağlam closed form either. Its Table 1 shows repricing times with a spread far wider than the exponential model it fits, which fits the earlier point that real traders reprice on events, not on a clock. It also has a few slips, among them ASX Trade latency printed as 300 ms where the 2020 paper has 300 µs, and four N values in Table 8 with stray digits.
- *Limits and gaps*
  - *Fell short:* the Journal of Risk version of the Manahov study is still read from its abstract only. Two references in the Le et al. companion look wrong to me and I haven't opened them to confirm.
  - *More resources:* a library copy of the Journal of Risk article, which sits behind Risk.net's subscription. An interlibrary loan request is in.

## 2026-12-02 (Wed) · the model papers and the Ethereum delay paper

- **Menkveld and Zoican (2017):** Read all of it, proofs included ([note](../library/menkveld-zoican-2017-exchange-latency-liquidity.md)). It's a model of the exchange's own latency, the same for every trader, and shows a faster exchange can widen the spread when there is little news per liquidity trader. No data, no √Δt, and it doesn't cite Moallemi and Sağlam, so it doesn't test the closed form. What I take for 02 is a cleaner way to state a limit of replaying a book, that it can't see orders already in flight. When I recomputed the figures, Figure 5 matched but Figures 3 and 6 didn't, and the threshold in equation (8) doesn't match the quadratic its proof starts from. The direction of every result survives.
- **Foucault, Kozhan and Tham (2017):** Read the article through, appendix included, but not its Internet Appendix ([note](../library/foucault-kozhan-tham-2017-toxic-arbitrage.md)). Reuters FX in 2003 and 2004. Spreads are wider on days when more arbitrage gaps come from news rather than passing price pressure, and when arbitrageurs win more of the races to stale quotes, with the second instrumented by the AutoQuote API launch. It doesn't cite or test Moallemi and Sağlam. What stays with me is the shape. Here being slow costs you a race against a gap that dies at some rate, which would look like a decay in delay, not a square root. I'll raise it when the prereg draft is next revised. The model and the appendix algebra check out apart from footnote 20 and h(ρ) in (A7). Several counts in the text don't reconcile with each other, listed in the note.
