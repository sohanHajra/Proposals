# 02 Integrity log

What I found when I went back over each piece of work, what I fixed, and what is still open.

## 2026-11-28 · Step 0

- **Open:** The Step 0 rules were written before the runs (11:58 and 12:15 CST) but committed after them. Git can't show the order. Said so in the rules file, the README and the notebook.
- **Checked:** ETHUSDT and 1000PEPEUSDT were run first as a code check, after the rules were written. Disclosed in the notebook. Neither changed a threshold.
- **Checked:** The tidied script reproduces the original run exactly on those two symbols.
- **Checked:** The universe is every listed USDT perpetual on each day, with no symbol added or dropped by hand. Empty files are listed in each day's summary.
- **Checked, bias:** I first told myself crypto alone was enough because the pass rule was met. On a second look the symbols below 0.40 are mostly thin books, so liquidity and r move together. The README says crypto can run the test but not settle it.
- **Open:** Both days were test days for BTCUSDT in 01. That was a different question and Step 0 never computes a latency cost, but the overlap is noted. They are build days for 02.
- **Open:** No literature review in this folder yet. The README's line that no direct test has turned up is from my own search so far and stays provisional.

## 2026-11-28 (evening) · literature before the preregistration

- **Checked:** Every paper named in the notebook entry was read in full before I wrote about it, with what I left unread stated in each library note.
- **Open:** Garvey (2012) is on loan and unread. The no direct test line stays provisional until it is read.
- **Checked, bias:** Gao and Wang drop delayed orders whose price moved. I noted it so the replay doesn't inherit a filter that would hide the cost being measured.

## 2026-11-30 · Garvey's manuscript and three more papers (written up 2026-12-03)

- **Closed:** Garvey (2012), open since 2026-11-28, was read on 2026-11-30 in the author's September 2011 manuscript, which the author shared. The printed version is still unread, and the note and the review row say so.
- **Found and fixed:** Going over what I had read for 02, Gao and Wang's Appendix B proofs and figures and Ende, Uhle and Weber's figures hadn't been checked. I went back for both the same evening, and each note says when.
- **Found and fixed:** A first draft of the Garvey note called it the only empirical study of latency cost. Garvey and Wu (2010) is one too, so that line came out before the note was committed.
- **Checked:** Ma, Saggese and Smith's equation 3 against a numerical integration and a simulation of their own setup. The printed sign of its second term is wrong and their charts follow the corrected form. The note says to use the corrected one.
- **Checked, bias:** Garvey's volatility coefficient runs against the model. It's a control in a regression on delays of seconds, with a cost not scaled by the spread, so I didn't count it against the closed form.

## 2026-12-01 · Read papers and two appendices

- **Checked:** Each note's numbers were checked against the page they come from, and every figure was looked at a second time in the evening. No note changed.
- **Found and fixed:** Manahov's results were first noted from the main text only, with the appendix unread and said so. Once the appendix was in hand every quoted number was checked against it and the mismatches are written into the note. The 63% share of August profit at 0 to 20 ms now carries the caveat that the horizon bins add to more than the monthly total.
- **Checked, bias:** I didn't drop Manahov because its tables look unreliable. The note says which numbers I won't cite and why, and the cancel probabilities are kept only as a rough sense of order life.
- **Open:** The Journal of Risk version of the Manahov study is judged from its abstract only. The ES price level in Manahov's data sample is from my memory, not checked; the tick size point stands without it.
- **Checked:** The Le et al. companion (2019) was read in full in the evening. Every star was tested against its standard error and every N against Table 1 and the large plus small split. The slips are in its note, and the 2020 note now says when the companion was read. Two reference corrections in that note are my belief and are marked as unopened.

## 2026-12-01 · the Google Scholar pass (written up 2026-12-03)

- **Checked:** Google Scholar's citers of the journal record and the 2010 working paper record were matched against the OpenAlex, OpenCitations and Semantic Scholar lists before screening, so each of the 51 new works is counted once. The counts in the review's search section match the raw lists.
- **Checked, bias:** None of the 51 tests the closed form. The claim stays "no direct test found in my search" and wasn't made any stronger because Scholar turned up nothing.
- **Open:** The 51 were screened on title and abstract only. The review says so.

## 2026-12-02 · Wednesday's reading

- **Checked:** Menkveld and Zoican. I recomputed equations (6), (8) and (10), the derivatives behind Propositions 2 and 4 and Corollary 6, and every figure from its caption's values. The mismatches are written into the note with my numbers, and the one that may be my own misreading (equations 3 to 5 against 6) is marked as such.
- **Checked, bias:** It would be easy to read the hump shaped spread result as support for a curve with a turning point in 02. It isn't. The model's delay is the exchange's and is shared by everyone, and the note says so.
- **Checked:** Foucault, Kozhan and Tham. I solved the model again and matched (13) to (17) and (A1) to (A6), recomputed every derived number in the text, and checked each first stage F against the squared t on AD. The note lists what doesn't reconcile and says the Internet Appendix is unread, so nothing in it is claimed as checked. The reference list slips are from my memory of those papers and marked that way.
- **Checked, bias:** The race idea is tempting as a rival to √Δt for 02. I wrote it as a guess from their model, not a finding, and left the plan unchanged.
- **Checked:** Rojček and Ziegler. Every claim in Observations 1 to 7 against its table, the average welfare rows against weighted group rows, and the settings that appear in more than one table. The mismatches are in the note with the numbers. Values from the right axis of Figures 2 and 6 and from the book plots are marked as rough, and the robustness runs the text describes are marked as not shown, so nothing in them is claimed as checked. The paper is cited in the order its title page gives.
- **Checked, bias:** The finding that a speed bump can improve fills is easy to read as a reason to expect a mild delay cost in 02. It's a result inside an equilibrium model with one share per trader and no clock, so I used it only as a reason to look at the whole distribution of outcomes, not as an expectation about the size of the cost.
- **Checked:** Zhao. Every percentage and ratio in Table 5 and Section 5.2 against the loss levels and percentiles, the headline value of time, the daily loss arithmetic, the MEV overlap, and the sample sizes across Tables 1 to 5 and D.2 to D.8. The derivative behind equation (17) and the P₁ formula in Appendix B by hand. The existence and identification proofs I followed but didn't try to break, and the note says so. Values from Figures 2 and D.3 to D.10 are marked rough. The ETH price, the gas schedule version and one reference spelling are from my memory and marked that way. Nothing that needs the data is claimed as checked.
- **Checked, bias:** The 1% volatility share in footnote 21 is the kind of number that is easy to use against √Δt. It's revealed preference over seconds of settlement delay in one calm month, not a measure of what a late order pays in a book, so the note uses it only as a caution and the plan is unchanged.

## 2026-12-02, afternoon · the Foucault, Kozhan and Tham Internet Appendix

- **Checked:** Every number quoted in the note was read off the table itself, and every claim the article makes about an Internet Appendix table was checked against that table. The two that don't hold (depth, five minute impacts) are in the note with the numbers. Significance stars were checked against the critical correlation for the sample size. Figure IA.4.2 values are marked rough.
- **Found and fixed:** The note said the Internet Appendix was unread. It now says when and how it was read, and the open questions on it and on the month fixed effects are updated. The month dummy point is stated as shown for the forecasting regression only, and very likely for the main tables.
- **Checked, bias:** The weak 2005 to 2011 speed results and the falling π^tox could be read as evidence against the race idea for 02. They're OLS without an instrument in FX a decade before my data, so I noted them as a limit of the paper and left the 02 plan as it was.
- **Open:** Whether the duplicated adjusted R² row in Table IA.3.2 belongs to Panel C or D can't be settled without the authors.

## 2026-12-03 · rerunning Step 0, and another look at the notebook

- **Found and fixed:** Step 0 had no command to rerun it and no environment written next to it, though the front page says every number comes from code with a pinned environment. There's now a Makefile that uses the 01 environment and a section in the README. Two symbols rerun from fresh downloads match the committed table exactly, and both days' summaries rebuild with no difference.
- **Found and fixed:** The 2026-12-02 afternoon notebook entry said π^tox falls to about 0.5 after 2009. My note reads Figure IA.4.2 as 0.6 to 0.7 in 2010 and 0.3 to 0.55 by late 2011. The line now matches the note.
- **Checked:** Step 0 uses the full quoted spread for δ. That is the spread in Moallemi and Sağlam's model, where a buyer pays up to δ above the bid, so r and the 0.40 limit are measured on the same footing.
- **Checked:** The reading depth claims in the notebook for the 2026-12-01 and 2026-12-02 papers agree with what each library note says I read.
- **Open:** In the model check predictions, D1's limit is written as S(T_i) minus cσ√Δt, and S isn't defined in that file. Read as the bid, a sell limit below the bid would make no sense. The file was committed before any code, so I'm leaving it as it is. Which price S stands for has to be written down here before the first simulation run.

## 2026-12-03 · closing the literature review

- **Checked:** Every row's reading depth against its library note. Where only part of a paper was read (the 2020 Baldauf and Mollner appendix, the Kirilenko proofs, some Scholtus and van Dijk figures, the published main text of both Baldauf and Mollner papers) the row says so, and the opening line no longer says every work was read in full.
- **Checked:** The Unverified list holds only works I located but didn't read, and none of them is leaned on anywhere else in the review.
- **Checked:** The Google Scholar pass of 2026-12-01 is in the search section, and nothing says Scholar wasn't gone through.
- **Found and fixed:** The Almgren row said the model check tests both readings. Nothing has been run yet, so it now says it will.
- **Checked, bias:** Scholtus and van Dijk find delay hurts more on calm days, and their loss grows faster than a square root from 100 ms to 1 s. Both are easy to read as evidence against the closed form. They're measured on strategy returns with market orders only, so the review doesn't use them that way.
- **Open:** Scholtus and van Dijk's Table 3 and their text disagree on whether 50 ms is significant for SPY at 60 seconds on calm days. It's in the note and can't be settled without the authors.

## 2026-12-03 · second pass on the papers

- **Found and fixed:** Five rows said less had been read than now has (Scholtus and van Dijk, both Baldauf and Mollner papers, Kirilenko, Sowers and Meng, Baron et al.), and four rows that rest on a preprint didn't say the published version was unread or had been compared. Two more rows (Moallemi and Sağlam, Albers et al.) now say the journal's own supplementary file was compared, and the Almgren row's pronouns were replaced with the name. Each now says what was read and against what.
- **Found and fixed:** Every new slip in the notes was checked a second time against the PDF. Eight needed rewording or a page fix (a page number in the 2020 Baldauf and Mollner appendix, the SPY spread ratio in the 2022 paper, which is about 2.8 times in the plotted window, two Scholtus and van Dijk lines that read as conflicts but are loose wording, the base for Scholtus and van Dijk's fleeting order shares, one Budish page, the incomplete fee rename in Cartea and Sánchez-Betancourt, and the page mapping for Moallemi and Sağlam's companion).
- **Found and fixed:** Some note wording was firmer than the check behind it. "That is false" on a Kirilenko proof step now says it doesn't hold as printed, and the claim about the SSRN file says I couldn't download it to confirm.
- **Checked:** No new slip changes a result the review leans on.
- **Open:** Scholtus and van Dijk's 50 ms conflict still needs the 2014 thesis. The published versions listed in the notebook are unread and stated as such.

## 2026-12-03 · rereading the review and the notes in the afternoon

- **Found and fixed:** The review's line on the shape against delay said only Stoikov and Waeber and Cartea and Sánchez-Betancourt (2023) report more than one latency. Ende, Uhle and Weber, Scholtus and van Dijk, Cartea and Sánchez-Betancourt (2021), Gao and Wang, Albers et al. and the two Garvey papers do too, each with a different measure. The line now lists them and says what each measures.
- **Found and fixed:** The Gao and Wang row named Cartea and Sánchez-Betancourt (2021) as the nearest replay of one decision across delays on the taker side, while the Scholtus and van Dijk row called that paper the closest empirical replay. The Gao and Wang row was written before Scholtus and van Dijk was added. It now names both and says what separates them. Scholtus and van Dijk delay the execution of the same rule decisions on a book rebuilt from Nasdaq's feed. Cartea and Sánchez-Betancourt aim clones of one real FX taker's orders at stale quotes, so the delay changes which quote is targeted, not when the order lands.
- **Checked:** 01's released review names Cartea and Sánchez-Betancourt as the nearest replay on public data. Scholtus and van Dijk used Nasdaq ITCH from 2009, which isn't public, so 01's qualified line still holds and I left the released folder as it is.
- **Found and fixed:** The Scholtus and van Dijk row read as if delay hurt on volatile days too, only less. On volatile days delays of 50 to 200 ms raise SPY's winning returns slightly and significantly (Table B.2, checked against the paper). The row says so now, and the line on whether price risk makes being late expensive says it runs the other way from the closed form and counts for neither side.
- **Found and fixed:** The second pass entry above said the Kirilenko, Sowers and Meng note now says the SSRN file couldn't be downloaded. Only one of three places did. Two lines still said I had opened the file and that it is the published article. Both now say I checked SSRN's listing and couldn't download the file.
- **Found and fixed:** The opening paragraphs of the Budish, Cramton and Shim, Cartea and Sánchez-Betancourt (2023), Baron et al. and Albers et al. notes still said a journal version or supplement was unread, though a section further down says it was read. They now say what was read until 2026-12-03 and point to that section.
- **Found and fixed:** The notebook said two constants in the Kirilenko appendix were taken from the textbook. The note says the Burkholder and Doob constants were taken on trust, not checked against Karatzas and Shreve. The notebook line now matches the note, and the review row says the same.
- **Found and fixed:** The notebook had no entries for the reading of 2026-11-30, the Google Scholar pass of 2026-12-01 or the equity data decision of 2026-12-02. Each is now written up under its own date and marked as written up on 2026-12-03, and the same goes for the two backfilled entries in this log.
- **Found and fixed:** The 02 README said Nasdaq data only, where the plan since 2026-12-02 is Nasdaq and NYSE. The front page said equities come next, where the model check comes next. Both now match the plan. PROPOSAL.md keeps the original Nasdaq only scope, since it is the proposal as written on 2026-11-29.
- **Found and fixed:** Two notes named where my copies were kept instead of saying I held a copy, and the Garvey note used "his" for the author. Both are reworded. The library index now lists 02 for every paper in its review.
- **Open:** model-check/PREDICTIONS.md line 7 uses "his" for Almgren. It's a wording slip in a file frozen before any simulation code, so I've left it as committed.
- **Found and fixed:** Smaller wording. Stoikov and Waeber's trader mostly loses value as latency grows (one cell rises from 1 to 100 ms), the Kirilenko row says no earlier version I could open, the model check will test the repricing question rather than settle it, and the Ogunsakin line says only what I saw when locating it.
- **Checked:** The Moallemi and Sağlam note gives Theorem 6 as working paper pp. 53 to 54. The statement runs over those two pages and the non Gaussian conjecture follows on p. 55, which the note cites on its own, so the page range stays.

## 2026-12-03 · the published versions and the Scholtus, van Dijk and Frijns news paper

- **Checked:** I read the published Baldauf and Mollner (2020) and its 103 page Internet Appendix, the typeset Baldauf and Mollner (2022), and the journal versions of Stoikov and Waeber, Gao and Wang, and Lehalle and Mounjid in full, each compared with the version I had read before. No number or result the review leans on changed.
- **Found and fixed:** Stoikov and Waeber's printed method step is 1000 ms where the preprint said 100 ms, which matches their Figures 3 and 5. The note now gives 1000 ms, and its line on the signal decaying within about a second is narrowed to what Table 1 shows.
- **Found:** The typeset 2022 Baldauf and Mollner prints the SPY plot as Figure 1 under the XSP caption, so its XSP numbers can only be checked against the working paper or the manuscript. The note says so.
- **Found:** Checking Lehalle and Mounjid's Appendix A line by line, the step where the bid queue runs out keeps the price where Section 3 drops it a tick, and the appendix fills one event later. Both are in both versions and don't change how I use the paper.
- **Found and fixed:** Gao and Wang's note gave the Figure 3 and 4 flows as 0.4λ and 0.7λ where the paper has them relative to λ+_GE. Two slips that were in their preprint all along are now listed.
- **Found and fixed:** The Scholtus and van Dijk note's open question on how the news paper frames the 1 s figure is answered. It quotes 2.03% bare, which matches the calm days cell of the 2012 Table 3, not the all days figure.
- **Checked, bias:** The news paper's loss is larger on high VIX days, which is easy to read as support for the closed form. It's a missed drift on market orders, so the review doesn't use it that way.
- **Open:** Scholtus's 2014 thesis is still needed for the 50 ms clash. The news paper's Internet Appendix, and whether its exit moves with the delay, are unread. Garvey (2012) stays read in the author's manuscript.

## 2026-12-04 · rederiving the closed form

- **Checked, logic:** Each step in model-check/DERIVATION.md was done by hand first and then checked in sympy. All eighteen checks agree. Two more were added the same night for the bound after Lemma 2 (see the entry below). The small delay argument is a heuristic version of Theorems 2 and 3. The file says so, and that their Appendices A to C were followed, not redone.
- **Checked, source fidelity:** Equation, lemma and page numbers checked against the published article. The working paper and the published version print the same statements.
- **Checked, bias:** The rederivation was written before any simulation code existed, so nothing in it was shaped by a simulated number.
- **Checked, bias:** Every setting the predictions left open (the grid of delays, the number of paths, the grid for D1's shading, how each prediction is read) is in model-check/DEVIATIONS.md and was committed with the simulation code before any simulation was run. D1's shading is chosen on separate paths from the ones its cost is reported on.
- **Open, logic:** PREDICTIONS.md says L can't cost less than the best D1 policy because any L policy is open to D1. On a second look that isn't airtight. A buyer in L fills against the bid at the start of its interval and a buyer in D1 against the bid when it arrives, so D1 can't copy an L policy exactly. I'll report the comparison at every delay as a comparison, not as a check on the code.

## 2026-12-04 (night) · the model check results

- **Checked, logic:** The simulated latency model sits within two standard errors of the exact dynamic program at all thirteen delays, a check on both pieces of code.
- **Open, logic:** The two D0 arms have known values. D0 with μΔt misses its exact gap by more than two standard errors at four of thirteen delays, and D0 with the exact chance misses zero at three, with mixed signs. That's more often than chance would give. Either it's chance across many intervals or the error bars on near zero differences are a little narrow. Said in the model check README, not yet chased.
- **Checked, bias:** Every run is reported, the second million at four delays came from a rule written before the first run, and D1's shading was picked on separate paths. P1 is reported as in between on the rerun rather than rounded to a pass.
- **Checked, source fidelity:** Figure 7 and Figure 5 values are read off the charts and marked as quoted. The README says the slot count that reproduces Figure 7 differs from Section 3's count, without calling either wrong.
- **Found and fixed:** The bound after Lemma 2 is now written up. My rederivation differs from the paper on its lower side and gets the same $O(\Delta t)$ conclusion with a slightly larger constant. Checked by hand, in sympy (steps S5b and S5c) and numerically at 50 digits over 944<!--nc--> settings of $\mu$, $T$ and $\Delta t$, none of which met the printed lower side. The published page (p. 1079) was viewed as an image to make sure it isn't a misprint in my copy.
- **Checked, bias:** Worded as where my rederivation differs, not as a verdict on the paper, and the conclusion it supports is stated as unchanged.

## 2026-12-07 · following up the D0 arms

- **Checked, logic:** The open item from the model check results. Batch means from the batches on disk give error bars about 0.96<!--c:d0.se_ratio--> as wide as the per path ones, so they weren't too narrow. A fresh run of 20<!--nc--> million paths at 10<!--nc-->, 100<!--nc--> and 500<!--nc--> ms, rule written first, shows no z score past 1.25<!--c:d0.maxz--> (p = 0.72<!--c:d0.p--> for the six together). Read as chance in the main run, not a bias. The P1 reading on the rerun stays in between and no prediction or reported number changes.
- **Open, logic:** Only three delays were rerun, so a small bias at the shortest delays isn't ruled out. Found and checked after the main results, so it's a follow up, not part of the registered check.


## 2026-12-12 · closing the undefined S in the predictions

- **Checked, logic:** The 2026-12-03 open item on D1's limit in the model check predictions is settled. DEVIATIONS.md takes S as the best bid, as in Moallemi and Sağlam Section 2, and writes the limit as the bid plus δ minus cσ√Δt. It was committed in 4a18321 before any simulation code (55c6006), so the definition came first. PREDICTIONS.md stays as committed.
- **Open, kept as is:** PREDICTIONS.md line 7 still uses "his" for Almgren, and line 19 shows the shading term as "c,σ" on GitHub. Both are wording only, in a file frozen before any code, so I'm leaving them as committed.

## 2026-12-23 · the solver

- **Found and fixed:** The speed check took the table's build time from the workers' timers, which only covered part of a table built in pieces. Fixed in the check code before the counted run. It doesn't touch any pass rule.
- **Found and fixed:** At $r$ = 50<!--nc--> the best premium climbs past the model check's search range. Written under Deviations in solver/PREDICTIONS.md in 2912d1f, before the first checks results (7169e8f). Slots that stay inside the old range use the same arithmetic, and A1 still reproduces the model check exactly.
- **Open, logic:** B2 and B5 fail. A simulation agrees with the solver at the five points I checked, so they look like the model, but there's no worked explanation yet and no tolerance was changed.
- **Open, logic:** Cells with $\mu\Delta t \ge 1$ are refused, and the rule for busy symbols at long delays isn't written yet.
- **Checked, bias:** solver/PREDICTIONS.md was first committed in c0672c8, ahead of every solver results file, and since then only its Deviations section has changed. Every check that ran is reported, passes and failures both.
- **Checked, logic:** Every number in the solver README and this entry points at a results file, and every solver results JSON carries its code commit.

## 2026-12-23 · the buyer chance per slot

- **Checked, source fidelity:** What the paper says about arrivals is quoted from the published article, Section 2 (p. 1074), Section 3 (p. 1076), endnote 12 (p. 1085) and Section 4.3 with Lemma 2 (p. 1079). The notebook says the paper treats $\mu\Delta t$ as a stand in for Poisson arrivals, which is how endnote 12 and Section 4.3 put it, and doesn't claim the authors would choose A.
- **Checked, bias:** solver/PREDICTIONS_fill_chance.md was committed in f51abb9, before the code (102a08d) and before any result. Every check ran once at c0bfa99 and every check is reported, P2's fail included. Its tolerance wasn't changed. The follow up rule went under Deviations in 3865b96 before the follow up ran.
- **Found and fixed:** The first P2 run crashed on an underflow before writing anything. The fix moved one comparison into logs. Two steps run at the crashed commit were deleted unread and everything was rerun at the fixed one.
- **Found and fixed:** The Deviations entry was first dated 2026-12-24 when it was written on 2026-12-23. Corrected to the day it was written.
- **Checked, logic:** A lives in its own module and core.py is unchanged, since the cache refuses to load when that file's hash changes. P7 confirmed core.py, dp.json, every older results file and every predictions file hash the same as before, and the default simulator reproduces the stored D1 numbers.
- **Open, logic:** The recommendation for A is mine and isn't in the preregistration draft yet. The Poisson simulation shares the model's own rule that a buyer meets the order at the bid from the start of the slot, so it checks the arrival count and nothing about timing inside a slot.

## 2026-12-26 · rule A in the solver, the replay probe, build day inputs

- **Checked, bias:** The heavy and median symbols were picked by a rule written before any L2 download or timing. When the file sizes showed MOVRUSDT, not BTCUSDT, as the largest L2 file, I reported it and kept the pick. The 100<!--nc--> MB file for a linearity check was chosen by its size before any timing, and Tardis refused it, so it adds nothing.
- **Checked, data:** No 02 test day was downloaded or opened. The stand in heavy day, CryptoStruct BTCUSDT 2026-10-14, was an 01.b test day and is not a 02 build or test day. Its hash is in the 01.b manifest. The Tardis file sizes came from response headers and include build days only. The manifest rows for the MEUSDT files were committed before the probe runs that are reported, and the BTCUSDT rows before the build day inputs were computed. Those BTCUSDT files were fetched for 01 on 2026-11-20 and only hashed for 02 now, which the rows say.
- **Found and fixed:** The first probe runs ran with other jobs on the second core and before the code was committed. All reported runs were redone one after another at the commit the results carry. The early timings are mentioned in the notebook only as a reason the numbers are rough.
- **Checked, logic:** The rebuilt MEUSDT book gives Step 0's time weighted spread to within 0.01%<!--nc-->, and the build day runner gives Step 0's σ and δ for BTCUSDT exactly, so both paths agree with code that was checked before.
- **Open, logic:** The whole run estimate scales one 10.7<!--nc--> MB file up to files a hundred times larger, and the per setting work in the probe is a stand in. μ counts every row of the trades file, and I haven't checked whether Tardis rows are single fills or aggregated taker orders, which changes $\mu\Delta t$.

## 2026-12-27 · μ per taker order, the mean flag, the draw code, loaders and queue rules

- **Checked, source:** What a Tardis trades row is comes from two places I read today, the binance-futures data page and the CSV data types page on docs.tardis.dev, and from the files themselves (consecutive trade ids, several fills in one millisecond at one price). I didn't read Binance's own stream docs for the futures trade stream.
- **Checked, bias:** The taker order rule and the mean flag were written in my plan file before either was run, and both were agreed the evening before. The mean flag is a change made after seeing the build days and is labelled that way in the notebook. Neither was tuned on what it produced; the mean flag still marks all but one cell, and I kept it.
- **Checked, logic:** The rerun gives the same σ and δ as the 2026-12-26 files and the same row count μ, so only the counting changed. The queue functions give the same fills as 01's passive leg on every random path in the test, with the three rules disagreeing on a good share of them, so the check isn't trivial.
- **Open, logic:** The taker order rule merges two same side orders that land in one millisecond. The price check catches only merges that show in prices, so the real merge rate is unknown.
- **Open, design:** The symbol draw is held until the group split, the random procedure and the place of stock, ETF and commodity perpetuals are settled. Nothing was drawn, so no symbol was seen in a draw.
- **Open, source:** NYSE Integrated's start of day is read from Databento docs that describe CME, ICE and a 2024 note, not from a NYSE file.
- **Found and fixed:** A readme line had a doubled word after an edit; fixed.

## 2026-12-27 (evening) · the tick model and the limits status

- **Checked, source fidelity:** What the spec takes from Moallemi and Sağlam is quoted with pages, the Markov martingale remark (p. 1074, Section 4.4 on p. 1080) and Appendix D of the working paper, (D.2) and Theorem 4 on p. 52, Theorem 6 and (D.5) on p. 53, the conjecture for other jump laws on p. 55. Their Appendix D keeps the Brownian part and proves nothing for lattice jumps, and the spec says the tick model sits outside what they show. What it takes from Kirilenko, Sowers and Meng (ticks only, fair signs, variance tick squared over the mean gap) is from my library note, which read the paper line by line. Their gaps aren't exponential, and the spec says so.
- **Checked, bias:** PREDICTIONS_tick.md was committed in 4818ebb before any code. The Deviations entry (d940617) came after I tried the code by hand on a few of its own settings, which showed negative LC where q is above zero, and before the counted run (c47a405 at code 3e60166). K3 to K5 were kept as written and reported as failing, and the added K9 doesn't replace them. The look at mid change sizes on the three symbol days came before the spec and is stated in it. No LC number was used to pick a jump size; all three readings are reported and the choice is left open.
- **Checked, logic:** The search over premia is exact because the slot value is linear and increasing between jump values and jump values plus δ, and continuous from the left at each. K6 checked it against a fine grid at 300<!--nc--> random slots. With many small jumps the tick LC approaches the Brownian LC, the order of the gaps falls like one over the square root of λΔt, and with no jumps it equals the Brownian LC at σ = 0<!--nc--> to twelve digits. msdp/core.py, arrivals.py and model.py are unchanged, so the cache and every older result stand.
- **Checked, data:** Only build days and files with committed manifest rows were read. The tick runner recomputes σ, δ and μ from the raw files and gets the build_inputs_v2 values exactly. No test day was downloaded or opened.
- **Found, to fix:** measures.ticks_in_window counts 53<!--c:tk.me.noise--> float noise differences in MEUSDT's rebuilt mid as changes. It moves the MEUSDT means by about a tenth of a percent and no flag. The tick runner leaves them out. Fix with the replay runner, by 2027-01-02.
- **Open, design:** The tick model's jump size and the value without latency it is measured against where jumps can reach δ. Both change what the secondary compares, not H1 to H3.
- **Open, logic:** The Brownian premia valued under the tick bid give LC much closer to the Brownian number than to the tick model's own at short delays. If the replay's books behave like the tick bid, a replay of the Brownian trader measures the cost of using the wrong premia as much as the cost of delay. Stated in the notebook, not settled.
- **Checked, limits:** Every Limits and gaps block in the notebook now has a status line in the 2026-12-27 evening entry, fixed with its commit, planned with a date from the 02 plan, or why it can't be fixed. The old entries weren't edited. The README's Limits section was rewritten with the same statuses.

## 2026-12-27 (night) · whether (D.5) holds up

- **Checked, bias:** The rule for (D.5) holding up and the three new slot models went into PREDICTIONS_tick.md (d61416d) before any of their code (380639d) and before the one counted run (3eb9169). The path model was added to the plan before running anything, after looking again at the counted net results, and that look is stated in the Deviations entry. The rule was applied as written. The path model misses it only through cells where LC is zero to rounding, and that stays a fail.
- **Checked, logic:** First passage, one jump and path are tested against listing every path of up to seven jumps (and buyers, for path) at small λΔt, at the candidate prices and at prices off the lattice, and against a grid of prices. With no jumps all four models give the same LC. First passage is never worth more than net. The net results match results/tick and tick_checks.json, so nothing old moved.
- **Checked, source fidelity:** (D.2) allows at most one jump per slot with chance λΔt and (D.3) checks the order against the net move once per slot (working paper pp. 52 to 53), which is what the one jump model copies, with $1 - e^{-\lambda\Delta t}$ for λΔt. Nothing in the paper covers first passage or the path model, and the notebook says so.
- **Found and fixed:** measures.ticks_in_window counted float noise in MEUSDT's rebuilt mid as changes. Fixed by counting on the half tick grid (19949ab), with a test, and rerun into results/build_inputs_v3.
- **Open, design:** Which value without latency the tick model uses. (D.5) with the net slot model goes negative because of when buyers are counted, and with the path model it holds but rule A changes for the tick arm. To decide before the preregistration, by 2027-01-13.
- **Changed after the run:** Two phrases in the 2026-12-27 evening Deviations entry of PREDICTIONS_tick.md named me in the third person. I changed them to the first person after the run; what counts as (D.5) holding up and what follows from each outcome are unchanged from d61416d.

## 2026-12-28 · the crypto draw and the free Tardis pull

- **Checked, bias:** The rule for what counts as crypto went into my plan notes before the draw ran, after only counting how the eligible symbols split by type. The split and the random procedure were settled on 2026-12-27 before any draw. The draw was written twice, the second time only to add input hashes, and both gave the same 60<!--nc--> symbols. Nothing was downloaded for a symbol before it was drawn.
- **Checked, data:** Only build day files came down, each with its manifest row committed before anything read it. No held out, forward or test day was downloaded or opened.
- **Checked, logic:** array_split on 505<!--nc--> gives five groups of 51<!--nc--> then five of 50<!--nc-->, so the short groups sit at the high r end, as settled. The BTCUSDT probe ran alone on the machine; the downloads started after it.
- **Open, data:** 65<!--nc--> crypto symbols list a different tick today than Step 0 inferred. Not acted on; the replay infers its own tick per day.

## 2026-12-28 (afternoon) · drawn symbols' inputs, tick model on them, first engine

- **Checked, bias:** What each run would report went down before it ran, in my plan notes for the inputs and under Deviations in PREDICTIONS_tick.md for the tick model, with no pass rules to tune. The summary scripts were committed before they read any results. One extra statistic I'd drafted for the tick summary, a ratio of path to net, was taken out before it ran because it wasn't in the list I'd fixed.
- **Checked, data:** Only the 240<!--nc--> build day files of the drawn symbols were read, each through its committed manifest row. No held out, forward or test day was downloaded or opened.
- **Checked, logic:** The streamed inputs reproduce build_inputs_v3 on MEUSDT exactly when given the same tick, which is now a test. The tick runner's net values equal results/tick to the last digit. The engine matches a hand worked Section 3 trader on every one of 120<!--nc--> simulated paths, with crosses, buyer fills, a skipped slot, a market order and horizon sales among them.
- **Found and fixed:** The recovery pass rule as drafted would fail a correct engine most of the time. Caught while writing it down, before any recovery run. A fix is proposed in RECOVERY_TEST.md and waits on a decision, so nothing has run on it.
- **Closed, data:** The listed tick sizes fit every level price of the drawn symbols on both build days, which settles the open tick item from this morning for them.
- **Open, design:** The size of one unit, and whether a bid moving through a resting order fills it. Both before the lock.
- **Noted:** The tick_v2 and tick_draw stamps say "+changes" because the replay README was edited but not committed while they ran. No code file differed from 8a72537.

## 2026-12-29 · compiled engine, recovery run, dropped updates

- **Checked, logic:** The compiled engine gives the same floats as engine.py in every episode, bit for bit, on simulated model books at all six delays and on three real BTCUSDT windows (ten minutes in the tests, two of 20 minutes timed). The equality test was written and passing before the compiled engine was used for anything. A chunked feed gives the same values as one feed.
- **Found and fixed:** The compiled book scanned its whole array whenever a side emptied, about 200 times slower on the simulated books. Caught timing the recovery run before it started, fixed by counting levels per side; the equality tests passed again before the run. Values didn't change, so this isn't a fix after a failed run.
- **Checked, bias:** The recovery run went once, with the seeds, episode count and rule in RECOVERY_TEST.md, and the speed timing beforehand used other seeds and printed only times. Its pass is reported with its weak spot, a chi square p of 0.022 against a floor of 0.01. Fill at limit's large z at r 0.35 is reported in full beside the primary.
- **Checked, scope:** The recovery books can't tell the three queue rules apart (one unit at the ask, every cancel takes the level). Written down as a limit rather than read as agreement.
- **Checked, data:** The dropped update check was committed (6f815c1) before it ran. Only the drawn symbols' build day level 2 files were read, each through its committed manifest row, plus BTCUSDT 2026-10-01 for the windows and the timing. No held out, forward or test day was opened.
- **Noted:** The recovery cells carry two code stamps, 6f815c1 and 08c1087, because a results only commit landed during the run. No code file differs between them.
- **Open:** Whether the chi square sits low by chance or from something small and systematic in the simulated books. Not chased, since the run passed and a second run needs a decision.

## 2026-12-29 · DepthFeed (2026) note

- **Checked, source:** The note says the study is a vendor study with no named author, no DOI and no peer review, and that the company sells the data it uses. Reading depth names what I read (the page, its results files, script and query) and what I didn't (the books, two cited papers).
- **Checked, fidelity:** Every number in the note's claims table was matched to the posted results files, and the fee rule in the script to Polymarket's fee page.
- **Found:** The page's line that the same bitcoin order costs more at minute twelve than at minute four compares samples of different size and makeup, since only moments with the mid between ten and ninety cents are kept. Recorded in the note as the study's, not fixed by me.
- **Checked, scope:** Every link to 01 and 02 in the note is marked context. Nothing in 02 rests on it.

## 2026-12-30 · runner for real days, repricing arm, 120 build symbol days

- **Checked, bias:** The repricing arm's price rule and the runner's open choices were written in the replay README and committed before the first real run. The units were committed before any replay read them. Nothing was tuned after the build day numbers came in. The summary's count of days where V(0) isn't above V(cross) was added after I saw such days in the first files, and its commit says so. It only counts.
- **Checked, logic:** The runner gives the recovery values episode for episode on the recovery books, at three points and delays. The repricing trader matches zero latency exactly where the model says it should, and both engines agree on it to the last digit. The dropped level updates in the runner, 3,518,533<!--nc--> over the 120 days, match the dropped update check's 3.52<!--nc--> million.
- **Found and fixed:** The opening touch first assumed the first timestamp held only snapshot rows. REZUSDT on 2026-10-01 breaks that. Caught by the units run stopping on it, before any replay. Fixed to take every row of that timestamp, with a test, and the 2026-10-01 units were written by the fixed code.
- **Open, design:** 45<!--nc--> of 120<!--nc--> symbol days have V(0) at or below V(cross) under front, 48<!--nc--> under random and back, so their LC has no meaning as defined. The 1<!--nc--> ms premium rounds to zero ticks on 10<!--nc--> days. Measured LC sits far above the model at 1<!--nc--> ms on the days where it is defined. Reported as possible replay problems, not fixed.
- **Open, design:** The per episode values sit outside git in data/replay_values, hashed in each results file, while ENGINE.md says the results file holds every value. The departure is written in the replay README. Not settled.
- **Open, data:** The count of 117<!--nc--> of 123<!--nc--> for the notional floor in my working notes from 2026-12-28 doesn't reproduce. It is 116<!--nc--> of 120<!--nc--> with the 00:00 UTC mid. The 123<!--nc--> may have counted three files that aren't symbol days. Unchecked.
- **Open, all of the above:** each needs a decision before the lock. None is resolved in this entry.
- **Noted:** The 2026-11-01 units file carries an earlier code stamp (6b64731) than the 2026-10-01 one (7e2b570). The fix between them only changes files whose first timestamp also has updates, and none of the 2026-11-01 files does, since that run went through without stopping.
- **Checked, data:** Only the drawn symbols' build day files and BTCUSDT and MEUSDT on 2026-10-01 were read, each through its committed manifest row. No held out, forward or test day was downloaded or opened.


## 2026-12-30 (evening) · guards against bias before the 1 ms diagnostic

- **Checked, bias:** The plan for the 1<!--nc--> ms diagnostic, its stop rule and what counts as a fix are in STRESS_TESTS.md before any check has run. A fix can't be chosen by where LC lands, and every variant goes in the notebook with its numbers.
- **Checked, bias:** The rules for days where V(0) is at or below V(cross) and for zero tick premia were set after the build day replay. They are labelled as set after a look, dated 2026-12-30, and fixed before the lock. Tick gaps on all days go beside the LC ratio so the left out days stay visible.
- **Checked, data:** Nothing ran for this entry. No held out, forward or test day was downloaded or opened.
- **Open:** All ten diagnostic checks, and whether the gap at 1<!--nc--> ms survives them.
