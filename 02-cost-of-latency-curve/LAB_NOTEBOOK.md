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

## 2026-11-30 (Mon) · Garvey's manuscript and three more papers (written up 2026-12-03)

- **What:** Professor Garvey shared the September 2011 manuscript of Garvey (2012), since the Journal of Trading is no longer active. I read it all the way through, the text, every endnote and all seven exhibits ([note](../library/garvey-2012-latency-cost-information.md)). The same day I read Lehalle and Mounjid (2017) in arXiv v4, Ma, Saggese and Smith (2025) in arXiv v2, and the BIS working paper of Aquilina, Budish and O'Neill with all six appendices, each in full with every chart and table. Each has a note in the [library](../library/README.md).
- **Going back:** In the evening I went over what I had read for 02 so far and found two gaps. I hadn't worked through Gao and Wang's Appendix B proofs or read their figures closely, and I had quoted Ende, Uhle and Weber from the text and tables only. I closed both that evening. I followed each step of Gao and Wang's proofs without rederiving every line, and found one slip, the number of quotes in the Figure 4 text doesn't fit its caption. Ende's figures in the proceedings match the same charts reprinted in Ende's 2015 thesis.
- **What they add:** Garvey (2012) puts the mean latency cost on real broker orders at about one cent per marketable order, higher far from New York and lower for traders who look informed. Delays are seconds and the cost mixes information with delay, so it isn't a test of the closed form. Lehalle and Mounjid price lost control for a trader who can only act every few book events, with no Brownian price, and don't cite the 2013 paper. Ma, Saggese and Smith sit in the same family as the closed form, a Brownian bid and a limit order that goes stale before it lands, with no data. The sign of the second term in their equation 3 is wrong as printed, which I checked numerically, and their charts follow the corrected form. Aquilina, Budish and O'Neill measure races directly. A quote caught in a race lost about 0.3<!--cite--> bp within 1<!--cite--> ms and about 1.2<!--cite--> bp by 10<!--cite--> s for FTSE 100<!--nc--> stocks in 2015, the cost Moallemi and Sağlam leave out, and races finish in microseconds, faster than the shortest 02 delay.
- **For 02:** None of the four tests the Moallemi and Sağlam closed form, so "no direct test found in my search" stands. From Aquilina, Budish and O'Neill I noted for the preregistration draft that a resting order the market runs through fills at its own limit price.
- *Limits and gaps*
  - *Not read:* the printed Garvey article, the journal version of Lehalle and Mounjid, and the published QJE version of Aquilina, Budish and O'Neill, which I read the next day.

## 2026-12-01 (Tue) · six more papers, then a second look and two appendices

- **What:** Read Garvey and Wu (2010), Ding, Hanna and Hendershott (2014), Le, Le, Liu and Fong (2020), Manahov (2026) and Virgilio (2018), and the published QJE version of Aquilina, Budish and O'Neill. Each has a note in the [library](../library/README.md).
- **Second look:** In the evening I went back over every figure and every table in the six, cell by cell, and the QJE tables number by number against the working paper. Nothing in the notes needed correcting. Three small slips in Ding et al.'s online appendix were added to that note.
- **Appendices:** Read the QJE online appendix for Aquilina, Budish and O'Neill. Its numbers are the working paper's, so nothing changes. Read Manahov's online appendix, where every main text result sits. Several numbers in the text don't match the tables (November arbitrage count, the arbitrage window, the HFT execution probability, the order to trade ratios), and some tables can't be right as printed (correlations above 1<!--nc-->, R² and F that don't fit together).
- **For 02:** None of the six tests the Moallemi and Sağlam closed form, so "no direct test found in my search" stands. New from Aquilina Table VIII, FTSE 250<!--nc--> races lose money on average at 1<!--cite--> ms (−0.26<!--cite--> bp) and turn positive by 10<!--cite--> ms. One line added to the limits, that exchange delay grows with traffic (Virgilio).
- **Later, the Le et al. companion:** Read Le, Le, Liu and Fong (2019) in Annals of Operations Research, all 35<!--nc--> pages and every table ([note](../library/le-le-liu-fong-2019-multiple-spell-order-placement.md)). It doesn't touch the Moallemi and Sağlam closed form either. Its Table 1 shows repricing times with a spread far wider than the exponential model it fits, which fits the earlier point that real traders reprice on events, not on a clock. It also has a few slips, among them ASX Trade latency printed as 300<!--cite--> ms where the 2020 paper has 300<!--cite--> µs, and four N values in Table 8 with stray digits.
- *Limits and gaps*
  - *Fell short:* the Journal of Risk version of the Manahov study is still read from its abstract only. Two references in the Le et al. companion look wrong to me and I haven't opened them to confirm.
  - *More resources:* a library copy of the Journal of Risk article, which sits behind Risk.net's subscription. An interlibrary loan request is in.

## 2026-12-01 (Tue, evening) · Google Scholar's citing lists (written up 2026-12-03)

- **What:** Went through Google Scholar's lists of works citing Moallemi and Sağlam page by page, the journal record (101<!--nc-->) and the 2010 working paper record (34<!--nc-->), and reran Semantic Scholar (66<!--nc-->, nothing new). After matching against OpenAlex, OpenCitations, Semantic Scholar and the titles I already had, 51<!--nc--> works were new. I screened those on title, and on abstract where a title could touch latency cost.
- **What turned up:** Most are about networking, cloud, blockchain, hardware or HFT theory in general. None tests the closed form. The closest to an empirical replay was Scholtus and van Dijk (2012), which I read in full when closing the review. I also located a 2015 MSc dissertation that checks a model by simulation. I haven't read it, and it sits in the review's Unverified list.
- **For 02:** "No direct test found in my search" stands.
- *Limits and gaps*
  - *Fell short:* the 51<!--nc--> new works were screened on title and abstract, not read.

## 2026-12-02 (Wed) · the model papers and the Ethereum delay paper

- **Menkveld and Zoican (2017):** Read all of it, proofs included ([note](../library/menkveld-zoican-2017-exchange-latency-liquidity.md)). It's a model of the exchange's own latency, the same for every trader, and shows a faster exchange can widen the spread when there is little news per liquidity trader. No data, no √Δt, and it doesn't cite Moallemi and Sağlam, so it doesn't test the closed form. What I take for 02 is a cleaner way to state a limit of replaying a book, that it can't see orders already in flight. When I recomputed the figures, Figure 5 matched but Figures 3 and 6 didn't, and the threshold in equation (8<!--nc-->) doesn't match the quadratic its proof starts from. The direction of every result survives.
- **Foucault, Kozhan and Tham (2017):** Read the article through, appendix included, but not its Internet Appendix ([note](../library/foucault-kozhan-tham-2017-toxic-arbitrage.md)). Reuters FX in 2003 and 2004. Spreads are wider on days when more arbitrage gaps come from news rather than passing price pressure, and when arbitrageurs win more of the races to stale quotes, with the second instrumented by the AutoQuote API launch. It doesn't cite or test Moallemi and Sağlam. What stays with me is the shape. Here being slow costs you a race against a gap that dies at some rate, which would look like a decay in delay, not a square root. I'll raise it when the prereg draft is next revised. The model and the appendix algebra check out apart from footnote 20<!--nc--> and h(ρ) in (A7). Several counts in the text don't reconcile with each other, listed in the note.
- **Rojček and Ziegler (2016):** Read the SSRN working paper through, appendix, tables and figures included ([note](../library/rojcek-ziegler-2016-hft-limit-order-regulation.md)). A simulated limit order market in the Goettler, Parlour and Rajan style, where speed is how often a trader gets to look again, and a set of rules tried on it. None of the rules helps investors. It cites Moallemi and Sağlam once and doesn't test the closed form. The part I'll use is the speed bump on market orders, a fixed delay on a taker. Their held order arrives as a marketable limit at the price the trader saw and rests if the market moved away, and I have to make the same choice in a replay, so it goes on the list for the next prereg draft revision. No simulation errors anywhere, and the same asymmetric setting is printed with different numbers in Tables 3, 4 and 6.
- **Zhao (2026):** Read the June 2026 revision through, all 87<!--nc--> pages with the supplemental appendix ([note](../library/zhao-2026-cost-of-delay-ethereum.md)). Ethereum's fee auction in July 2021. Each bid is turned into a dollar cost per second of waiting, from how much waiting one more gwei buys. The median user values 30<!--cite--> seconds at $0.38<!--cite-->, and the daily loss is $9.88<!--cite--> million. It cites Moallemi and Sağlam twice and doesn't test the closed form. The cost is assumed linear in time and it's about block queues over seconds, not an order book over milliseconds. What I'll keep is footnote 21<!--nc-->. The part of the cost that moves with short run volatility, the channel Moallemi and Sağlam price, comes out at about 1%<!--cite--> of the marginal cost and 3%<!--cite--> of the realized loss, in a calm month. It's a reason not to assume price risk is what makes being late expensive. Every reduction in Table 5 reproduces. The top decile is $18<!--cite--> in the text and $16.04<!--cite--> in the appendix tables, the full sample baseline in Table D.6 is $9.49<!--cite--> million, not $9.88<!--cite-->, and a $600<!--cite--> cap on realized cost appears only in the appendix.
- *Limits and gaps*
  - *Fell short:* the Internet Appendix of Foucault, Kozhan and Tham isn't in my copy and is unread. Zhao's estimates rest on mempool data I can't get, so none of its numbers could be rerun, only checked against each other. Rojček and Ziegler describe sensitivity runs they don't show. A few reference slips in the notes are from my memory and not confirmed against the sources.
  - *More resources:* the FKT Internet Appendix from the journal site, and Zhao's mempool sample if it is released with a published version. Neither changes the 02 plan as it stands.
  - *Carried forward:* two points for the next prereg draft revision, the race shaped delay cost from Foucault, Kozhan and Tham and the arrival rule for a delayed taker order from Rojček and Ziegler.

## 2026-12-02 (Wed, afternoon) · the Foucault, Kozhan and Tham Internet Appendix

- **What:** Read the Internet Appendix to Foucault, Kozhan and Tham, all 29<!--nc--> pages, every table and the 2005 to 2011 figure. Added to the [note](../library/foucault-kozhan-tham-2017-toxic-arbitrage.md).
- **What it adds:** The robustness tables mostly hold up as the article describes them. Two of its sentences don't. Depth falls with ϕ significantly too, not only with π^tox, and five minute price impacts aren't "identical" to one minute ones, since ϕ loses significance there. The OLS effect of π^tox is about 24<!--cite--> times smaller than the IV one. The forecasting regression prints calendar month dummies, which fits my reading of how AD is identified. In 2005 to 2011 the ϕ effect sits entirely in its predictable part, and π^tox, read roughly off the plot, sits around 0.8<!--cite--> to 0.95<!--cite--> through 2009 and falls to about 0.3<!--cite--> to 0.55<!--cite--> by late 2011.
- **For 02:** Still no test of the Moallemi and Sağlam closed form. It gives no duration distribution, only daily means, so the race shaped cost stays a guess from their model. The plan doesn't change, and the two points for the next prereg draft revision stand.
- *Limits and gaps*
  - *Fell short:* values from Figure IA.4.2 are read off the plot and rough. None of the regressions can be rerun without the Reuters data.

## 2026-12-02 (Wed, evening) · equity data, decided (written up 2026-12-03)

- **Decision:** For the equity arm I'll buy Nasdaq and NYSE full depth order book data from Databento by the request, pricing each pull on the exact list of stocks and days before downloading, instead of taking a monthly plan. This replaces the 2026-11-28 line of Nasdaq only inside a one month window. Nasdaq days from a course data set may join if I get permission to use them.
- **Why:** paying by the request lets the days be fixed by a written rule rather than by what a one month window happens to cover, and NYSE adds a second US exchange to the deep book end of the range.
- **What stays the same:** the stocks are chosen by a written rule, and the raw files stay off GitHub under the data licence. The one page [proposal](PROPOSAL.md) still says Nasdaq only. I've left it as written, since it records the plan as it stood on 2026-11-29.

## 2026-12-03 (Thu) · a command to rerun Step 0

- **What:** Step 0 had no command of its own and no environment written down next to it. I added a Makefile that uses the 01 environment, pinned at the 01 release, and a short section in the README on how to rerun it.
- **Check:** With that environment I reran two of the quietest usable symbols from 2026-10-01, LYTEUSDT and CATUSDT, from fresh downloads. Every field matched the committed table exactly. Both days' summaries also rebuild from the committed tables with no difference.
- **A correction:** the 2026-12-02 afternoon entry said π^tox falls to about 0.5<!--nc--> after 2009. My note on the Internet Appendix has it near 0.6<!--cite--> to 0.7<!--cite--> in 2010 and 0.3<!--cite--> to 0.55<!--cite--> by late 2011, so I changed that line to match the note.
- *Limits and gaps*
  - *Fell short:* I didn't rerun a full day, so the other symbols rest on the original run. I can show that Step 0 reproduces under this environment, not that the original run used it.

## 2026-12-03 (Thu) · the literature review, closed

- **What:** Wrote up the [literature review](LITERATURE_REVIEW.md) for 02 and closed it. Before closing I went back over the citing lists for anything that looked like a replay at several delays and read five more papers in full or close to it: Almgren's comment on Moallemi and Sağlam with their reply, Scholtus and van Dijk, both Baldauf and Mollner papers, and Kirilenko, Sowers and Meng. Each has a library note.
- **What they add:** Scholtus and van Dijk is the closest empirical replay I found. They rerun technical trading rules on Nasdaq ETFs at delays from 10<!--cite--> ms to 1<!--cite--> s, but only with market orders, and they measure the loss against a strategy's own return, never against the spread. Almgren's comment matters most for the plan, since a replay at a fixed delay can't separate a decision delay from repricing at fixed times. The model check already has an arm for that. Kirilenko, Sowers and Meng suggest a cheap diagnostic, since a price that moves in ticks only looks like a diffusion over spans that cover many midpoint changes. The two Baldauf and Mollner papers are about speed as a rank in a race, not a delay in time.
- **Bottom line:** no direct test of the closed form found in my search. The review says how far the search went and lists what I located but didn't open.
- *Limits and gaps*
  - *Fell short:* the published versions of both Baldauf and Mollner papers weren't read, only working papers, and only about half of the 2020 appendix. The Kirilenko proofs were followed, not checked line by line (both filled in later the same day, see the next entry). Most citing works were screened on title and abstract only.
  - *Carried forward:* the tick diagnostic from Kirilenko, Sowers and Meng goes on the list for the next prereg draft revision, without changing the plan yet. Which price D1's limit is set from is still open (see the integrity log).

## 2026-12-03 (Thu, late morning) · going back through the papers properly
- **What I did:** I reopened the review, because closing it with parts of papers unread could leave a gap or a missed angle. I went back to the five papers from this morning and filled every part I had skipped. I read the whole 2020 Baldauf and Mollner working paper with every proof and appendix, the accepted manuscript of the 2022 paper against the working paper, every Scholtus and van Dijk figure, and Kirilenko, Sowers and Meng's Appendices A to D line by line with Figures 1 to 3. Then I checked every other row that rested on a preprint against the published version or supplement where I could get one free, and checked each slip I'd noted against the PDF a second time.
- **What changed:** no number or result the review leans on moved. Budish, Cramton and Shim, Cartea and Sánchez-Betancourt, Moallemi and Sağlam's companion and the Albers supplement all match the versions I had read. The notes now carry more slips, mostly typos in proofs, and none of them changes a main result. The two that matter most are footnote 67<!--nc--> of the 2020 Baldauf and Mollner appendix doesn't cover two exchanges, though the claim holds when I check it numerically, and the Baron et al. supplement has a fee adjusted 10th percentile that rises when fees can only lower revenue.
- **Bottom line:** still no direct test of the closed form found in my search.
- *Limits and gaps*
  - *Not read:* the published 2020 Baldauf and Mollner paper past its first pages and its Internet Appendix, the typeset 2022 version, Scholtus's 2014 thesis (to see whether its chapter settles the clash between Table 3 and Figure 9 over whether 50<!--cite--> ms is significant on calm days), and the published versions of Stoikov and Waeber, Garvey, Gao and Wang, and Lehalle and Mounjid. Each row says so.
  - *Followed, not rederived:* Moallemi and Sağlam's Appendices A to C. In the Kirilenko appendix the Burkholder and Doob constants were taken on trust, not checked against Karatzas and Shreve.

## 2026-12-03 (Thu, afternoon) · the published versions arrive

- **What I did:** I got the published versions I'd been missing and read each one in full against the version I'd read before. That's the 2020 Baldauf and Mollner article with its Internet Appendix, the typeset 2022 paper, and the journal versions of Stoikov and Waeber, Gao and Wang, and Lehalle and Mounjid. I also read a paper new to the library, Scholtus, van Dijk and Frijns on trading macro news, in its journal version and its Tinbergen discussion paper.
- **What changed:** no number or result the review leans on. Stoikov and Waeber's printed method step is 1000<!--cite--> ms where the preprint said 100<!--cite-->. The typeset 2022 Baldauf and Mollner prints the wrong plot as Figure 1. The news paper adds one more study that reports a loss at many delays, eleven from 10<!--cite--> ms to 1<!--cite--> s on SPY, but it's a missed drift on market orders, so it isn't a test of the closed form either.
- **Bottom line:** still no direct test of the closed form found in my search.
- *Limits and gaps*
  - *Not read:* Scholtus's 2014 thesis, still the only way to settle the 50<!--cite--> ms clash in the technical trading paper, and the news paper's Internet Appendix. Garvey (2012) stays read in the author's manuscript, since the printed version isn't reachable.

## 2026-12-04 (Fri, night) · checking the model before testing it

- **What:** Rederived the steps behind Moallemi and Sağlam's closed form by hand and checked each in sympy. Built a simulation with five arms on shared paths and buyers, the continuous benchmark, their discrete model both ways, Almgren's version and their latency model, plus the exact dynamic program. The details the predictions file left open went into model-check/DEVIATIONS.md before the first run. Everything is in [model-check](model-check/README.md).
- **What I found:** The algebra matches. The simulated latency model agrees with the dynamic program at every delay. The closed form is a few percent above the exact cost at short delays and below it at 500 ms. Almgren's version costs about 0.84<!--c:mc.d1l.0_05ms--> of the latency cost at the shortest delays and the ratio has stopped moving. The paper's own discrete model costs nothing measurable. So both sides of the 2013 exchange are right about what they each claim, and the question for 02 is which of the two a replay measures.
- **Runs:** One full run, a million paths at each of thirteen delays, and then a second million at four delays where a reading sat on the edge of an interval, as the deviations file said I would. Both are in the results. Before those, short test runs during the build, which aren't reported as results. The first dynamic program sweep crashed on delays that don't split 10<!--nc--> s into whole slots, and nothing was written.
- **Figure 7:** I only reproduce it with one more slot than Section 3's count. With Section 3's count the exact cost at 500 ms is 24.1%<!--c:mc.dp.500ms-->.
- *Limits and gaps*
  - *Fell short:* one parameter set. Almgren's version is limited to one fixed shading, so its cost is an upper bound. Appendices A to C followed, not redone.
  - *More resources:* none needed for this step. A time varying shading for D1 would tighten the bound and costs only compute.
  - *Carried forward:* the preregistration has to say whether the replay's delay is a decision delay or a repricing interval, or vary both.

## 2026-12-04 (Fri, late night) · the bound after Lemma 2

- **What:** Wrote up the one step of the rederivation I'd left open, the lower side of the bound in Section 4.3. Rechecked it by hand, added two sympy steps, and ran it at 50<!--nc--> digit precision over a range of settings.
- **What I found:** My rederivation differs from the paper there. The printed lower side needs $\log(1-x) \ge -x-x^2/2$, and that goes the other way for every $x$ between 0<!--nc--> and 1<!--nc-->. The gap is third order, so it only shows at long delays, 0.121785<!--nc--> printed against 0.120903<!--nc--> at 500 ms with the Goldman Sachs parameters. A slightly larger constant fixes it, and the point of Section 4.3, that the grid alone costs $O(\Delta t)$, stands. The published article prints the same line as the working paper.
- *Limits and gaps*
  - *Fell short:* this is my own reading of one inequality. If I've misread the statement I'd like to know.
  - *Carried forward:* I'll mention it, with thanks for the paper, when I write to the authors after 02.

## 2026-12-07 (Mon) · the D0 arms again

- **What:** The two D0 arms have known values, so they're a built in control, and in the main run they missed by more than two standard errors more often than they should. I checked whether my error bars were too narrow, using batch means from the batches already on disk, and then ran 20<!--nc--> million fresh paths each at 10<!--nc-->, 100<!--nc--> and 500<!--nc--> ms with new seeds. I wrote the pass rule before the run. The script is model-check/sim/d0_check.py.
- **What I found:** The batch means error bars are about 0.96<!--c:d0.se_ratio--> as wide as the ones I used, so the error bars were fine. In the fresh run no z score went past 1.25<!--c:d0.maxz-->, and the six together give p = 0.72<!--c:d0.p-->. I read the D0 code again line by line too and found nothing. So the misses look like an unlucky draw, and the P1 reading on the rerun stays in between.
- *Limits and gaps*
  - *Fell short:* three delays rerun, not thirteen. A bias too small to see at 1<!--nc--> million paths could still sit at the shortest delays.
  - *More resources:* none needed. Rerunning every delay at 20<!--nc--> million paths costs only compute if I ever need it.


## 2026-12-23 (Wed) · a solver for the whole model

- **What:** Moved the dynamic programme out of the model check into its own [solver](solver/README.md), so 02 can get the exact LC for any σ, δ, μ, Δt and T under both slot countings, plus a simulator of the trader and a cache for sweeps. I wrote every check it had to pass in [solver/PREDICTIONS.md](solver/PREDICTIONS.md) before any of the code, with rules and tolerances, trying to break it.
- **What LC depends on:** Dividing equation (10) by δ leaves three numbers, $r = \sigma\sqrt{\Delta t}/\delta$, the buyer chance $\mu\Delta t$ and the slot count $n = T/\Delta t$. So at a fixed T the cache is one table over $r$ and $\mu\Delta t$ per delay. A single table shared across delays would be wrong. B6 holds T fixed and rescales Δt, μ and σ together, which keeps $r$ and $\mu\Delta t$ but halves n, and LC moves by 0.022<!--c:sol.b6.held--> at the Goldman parameters.
- **What I found:** All but two of the 25<!--nc--> checks pass. The model check numbers come back exactly, the simulation agrees with the solver within 1.63<!--c:sol.d1.maxz--> standard errors at all eight points, no harder search or nudged policy beats it, and the cache stays within 0.14<!--c:sol.f1.worst--> of its error allowance. I cleared the check cache and ran every check a second time on the same cache table, and got the same results file byte for byte. The table itself was built once, so that repeat does not cover its build.
- **The two that fail:** B2 said LC net of its σ = 0<!--nc--> part never falls as Δt grows. It does fall at 13<!--c:sol.fu.latpoints--> of the 31<!--nc--> points I tried, always where $r$ is above 1.1<!--c:sol.fu.latmin-->. Plain LC falls only above $r$ of 2.5<!--c:sol.fu.lcmin-->, by at most 0.001<!--c:sol.fu.lcfall-->, and never at Goldman. B5 said LC settles over long horizons. At $r$ = 0.05<!--nc--> and $\mu\Delta t$ = 0.01<!--nc--> it goes 0.115<!--c:sol.b5.n100-->, 0.039<!--c:sol.b5.n1000--> and 0.020<!--c:sol.b5.n10000--> for n of 100<!--nc-->, 1,000<!--nc--> and 10,000<!--nc-->, still drifting. A simulation of the policy agrees with the solver at all five points I checked there, worst at 1.47<!--c:sol.fu.maxz--> standard errors, so I read both as how the model behaves, not as bugs. I don't have a worked explanation for either yet, and I haven't changed any tolerance.
- **A mistake before the run:** The speed check read the table's build time from the workers' own timers, but the table got built in pieces, so those timers missed most of it. I fixed that in the check code before the counted run. It now times a few nodes per delay and scales up.
- **Speed:** rough, on two shared cores. One symbol day solved directly at the six delays takes 0.27<!--c:sol.g.cell--> s, a sweep of 60<!--nc--> symbols by 15<!--nc--> days about 277<!--c:sol.g.sweep--> s, and the same sweep from the table 2.6<!--c:sol.g.tab--> ms. Building the table costs about 2,131<!--c:sol.g.build--> CPU seconds.
- **Still to decide before the preregistration:**
  - Cells with $\mu\Delta t \ge 1$ are outside the model and the solver refuses them. Busy symbols at 250<!--nc--> and 500<!--nc--> ms could land there, so I need a rule for them.
  - At large $r$ the search now widens past the model check's range and compares against $\ell = \pm\infty$. It's under Deviations in the predictions file, written before any check ran, and the preregistration has to say whether it keeps it.
  - How to use the Figure 6 count, the one that reproduced their Figure 7. Section 3 is the primary count in the solver.
  - Horizons other than T = 10<!--nc--> s, which need a direct solve or new tables.
- *Limits and gaps*
  - *Fell short:* the solver is exact for the model and nothing more. The two failing checks are found, not understood.
  - *More resources:* none needed. Dedicated cores would give cleaner timings.
  - *Carried forward:* the four decisions above go into the preregistration draft.
