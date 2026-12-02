# Foucault, Kozhan & Tham (2017), Toxic Arbitrage

## Citation
Thierry Foucault, Roman Kozhan and Wing Wah Tham (2017). *Toxic Arbitrage*. Review of Financial Studies 30(4):1053-1094. [doi:10.1093/rfs/hhw103](https://doi.org/10.1093/rfs/hhw103). Received March 25, 2015, editorial decision September 21, 2016, advance access December 30, 2016.

Read in the published version, pp. 1053 to 1094. Page numbers in this note are the journal's own.

## Reading depth
I read the article all the way through on 2026-12-02, the text, all 34 footnotes, Tables 1 to 5, Table A.1, Figures 1 to 3, the appendix (proof of Proposition 1, the derivation of Implications 3 and 4, the worked arbitrage example) and the reference list. Later the same day I read the Internet Appendix, all 29 pages, every table and both panels of Figure IA.4.2. Its tables don't copy cleanly as text, so I read each one off the page and checked every number I quote against the page itself. The Internet Appendix section below covers it.

What I recomputed. The model from scratch by computer algebra, the payoffs (5) to (7) from Table 1, the speed first order conditions (A1) and (A2), the equilibrium speeds (15) and (16), the spread (13), the duration formula (17), (A5) to (A7), and the sign claims behind Implications 3 and 4 on a grid of parameter values. On the data side, every number in the text that can be rebuilt from other printed numbers, the $131,319 trading cost figure, the 115 ms drop in duration, the effects of a one standard deviation move in ϕ, the $65.1 and $7,291.2 profit figures, the toxic shares, the worked example in Table A.1, and each first stage F statistic against the square of the t statistic on AD (all eight match to rounding). I can't recompute any regression coefficient or t statistic without the data. Values I give from Figures 2 and 3 are read off the plots and approximate.

## Core idea
Short lived arbitrage between linked assets comes in two kinds. When one price moves on news and the other is slow, the arbitrageur who trades on the gap is picking off a stale quote, and that is adverse selection for the slow dealer. The authors call it toxic. When the gap comes from a passing price pressure, the arbitrageur is in effect supplying liquidity, and nobody loses. So what should matter for spreads is the mix of the two (ϕ, the share of toxic opportunities) and how often the arbitrageur wins the race to a toxic one (π) (pp. 1054 to 1055).

## Model
- Two assets with the same payoff, a dealer in each, one arbitrageur, three dates (p. 1059). Dealer Y gets a shock with probability α, news with probability ϕ, a private liquidity need otherwise. Either way the gap is σ/2 (p. 1061, footnote 15).
- Table 1 (p. 1062) gives every payoff. I rebuilt (5), (6) and (7) from it and they match.
- Speed follows Foucault, Röell and Sandås (2003). Both sides spot the gap after an exponential time, rates γ for the arbitrageur and λ for dealer X, so π = γ/(λ + γ), equation (4). Speed costs are linear, cλ/2 (p. 1063).
- Proposition 1 (p. 1064). S_Y = 0, the spread S_X is equation (13), π* = ρ/(1 + ρ) with ρ = c_X/c_A, and the speeds are (15) and (16). All of it checks out when I solve the model myself.
- Implications (pp. 1065 to 1067). The spread rises with ϕ (1) and with the arbitrageur's relative speed (2). Average duration of an opportunity falls when the arbitrageur's speed cost falls (3) and falls with ϕ when α(4ϕ − 1) ≤ 1 (4). On my grid the condition in 4 is sufficient, as the paper says, not necessary.
- The point on p. 1089 is worth keeping. Only relative speed γ/λ sets π. Making everyone 100 times faster just plays the race over a shorter clock.
- Extensions to many arbitrageurs and two sided shocks are described but not derived; "available on request" (pp. 1067 to 1068).

## Data and methods
- Reuters D3000, every order and trade in USD/EUR, USD/GBP and EUR/GBP, January 2, 2003 to December 30, 2004, 485 days, time stamps to 10 ms (pp. 1056, 1068 to 1069).
- An opportunity starts when a new limit order makes the synthetic rate cross the direct one by more than 0.2 bps, equations (20) and (21), and ends with either a trade or a quote update (p. 1070). 172,044 opportunities.
- Toxic or not is decided as in Schultz and Shive (2010). If the initiating pair's rate reverts by the time the opportunity ends it is nontoxic, otherwise toxic (p. 1071). 83,488 toxic, 48%.
- Daily ϕ_t and π_t^tox, equations (22) and (23). Four illiquidity measures, quoted spread, effective spread, slope of the book and a one minute price impact (p. 1073).
- π is endogenous, so it is instrumented with a dummy for Reuters' AutoQuote API, which let traders send orders from their own programs. AD = 1 from August 2003, since the exact July date isn't known (footnote 26, p. 1079). Figure 3 shows the order to trade ratio moving from about 3.7 before to about 5.9 after, read off the plot, and still climbing to near 8 by the end of 2004 (p. 1078).
- Every regression has currency pair and month fixed effects, a time trend, the EBS version of the same illiquidity measure, the TED spread, volume and volatility controls. 483 days, 1,449 pair days (pp. 1076 to 1077).

## Main results
- Table 2 (p. 1075). Mean duration 1.554 s over all opportunities, 1.710 s toxic, 1.448 s nontoxic. Mean daily ϕ 0.501, π^tox 0.631, π^nontox 0.470, α 0.065. A toxic opportunity is 2.669 bps wide and leaves 0.651 bps of profit. 25% of all opportunities last under half a second (p. 1056).
- Table 3 (p. 1080). The first stage coefficient on AD is about 0.035 with t of 5.1 to 5.6 and F of 26 to 31. In the second stage π^tox has coefficients of 6.341 (t 4.55) on the quoted spread, 2.198 on the effective spread, 4.831 on the slope and 2.223 (t 3.43) on price impact. ϕ has 0.875 (t 3.53), 0.393, 0.575 and 0.428 (t 4.11). A one point rise in π^tox goes with 0.0634 bps more quoted spread, about 3% of a 2 bps spread (p. 1081).
- Table 4 (p. 1083). AD goes with a 6.7% shorter toxic duration (t −3.68), which the authors turn into about 115 ms. A one standard deviation rise in ϕ goes with a 5.6% shorter duration (p. 1084).
- Table 5 (p. 1086). Adding a macro announcement dummy, the dispersion of forecasts, VPIN and order imbalance barely moves the π and ϕ coefficients.
- Later sample, 2005 to 2011, without an instrument (p. 1089). Durations fall to 783 ms, ϕ is 40.5% and π^tox 80%. ϕ still matters (b2 = 1.330, t 7.06, on price impact), π^tox is positive but not always significant.

## Limits
- The test of the speed channel rests on a single before and after dummy over two years. With a time trend and month effects in the regression, I read "month fixed effect" (p. 1076) as calendar month of the year, since a dummy for each of the 24 sample months would absorb AD completely. If that reading is right, AD is identified mostly from January to July 2003 against January to July 2004, which is close to a year effect. Anything else on Reuters that changed between those two stretches goes into it. The exclusion argument (pp. 1078 to 1079) handles lower processing costs but not that.
- The toxic label is a heuristic on the initiating pair's rate at the moment the opportunity ends. The three update version (p. 1088) helps, but the share drops from 48% to about 40%, so the label is sensitive to the window.
- One market, three currency pairs, 2003 and 2004, an era of 1.5 second races. The authors argue relative speed is what carries over (pp. 1088 to 1089), and the 2005 to 2011 numbers in the Internet Appendix are the only evidence for that. Those are OLS with no instrument, the ϕ effect there sits entirely in its predictable part, and π^tox falls through 2010 and 2011, so they back the ϕ result better than the speed one.
- The model is one shot with a single trader on each side, and the race is exponential, so the arbitrageur's chance of winning doesn't depend on any fixed delay, only on rates.

## Internet Appendix (read 2026-12-02)
It has four parts. Descriptive statistics and correlations for 2003 and 2004 (IA.1), OLS in place of IV (IA.2), seven robustness tables (IA.3) and the 2005 to 2011 sample (IA.4). It holds no model work and no new data on durations beyond daily means.

What it shows
- **OLS against IV (Table IA.2.1).** The OLS coefficient on π^tox is 0.264 (t 1.78) for the quoted spread, against 6.341 in the IV of Table 3, about 24 times smaller. The other three measures run 0.133 to 0.238 against 2.198 to 4.831. The text says OLS is "in general, smaller" with weaker significance, which is true. The size of the gap is the part I'd keep in mind, because the IV rests on one before and after dummy.
- **Month fixed effects.** Panel A of Table IA.3.6 prints the month dummies by name, jan to nov, so ξ_{t,m} is the calendar month of the year in that regression, and the caption says the same ("a dummy equal to one if day t is in month m"). That fits my reading of the main tables. If it holds there too, AD is identified mostly from the same calendar months a year apart.
- **Hourly data (Table IA.3.1).** 10,293 pair hours, about seven hours per pair day, and the hours kept aren't stated. The first stage on AD is 0.044 to 0.046 (F 38 to 41), and π^tox stays positive on all four measures. AD cuts toxic duration by 0.153 in logs, more than twice the 0.067 in the daily Table 4. The text calls the hourly results qualitatively similar and statistically stronger, which holds.
- **Funding proxies (Table IA.3.2).** With dealer repo, CP minus T bill, or the Hu, Pan and Wang noise measure in place of TED, the π^tox and ϕ coefficients barely move (π^tox 5.778 to 6.039 on the quoted spread). Holds as stated.
- **Depth (Table IA.3.3).** π^tox lowers quoted depth (−8.128, t −3.97), and so does ϕ (−0.696, t −2.25).
- **Five minute price impact (Table IA.3.4).** π^tox is 3.395 (t 3.40) and ϕ is 0.307 (t 1.72), against 2.223 and 0.428 (t 4.11) with one minute impacts in Table 3.
- **Counts in place of ϕ (Table IA.3.5).** The log count of toxic opportunities raises all four illiquidity measures (t 3.78 to 4.62) and the nontoxic count doesn't (t 0.42 to 1.17), as the text says. In the duration regression the nontoxic count lengthens durations (0.116, t 3.37), which the text doesn't mention.
- **ϕ split into expected and surprise (Table IA.3.6).** Both parts raise illiquidity on all four measures in 2003 and 2004 (surprise t 2.16 to 2.47, expected t 3.16 to 6.02), as the text says. What the text leaves out is that π^tox loses significance on two of the four, the effective spread (0.763, t 1.20) and price impact (0.320, t 0.42), with first stage F of 8.4 to 11.9.
- **Stricter toxic label (Table IA.3.7).** Three updates instead of one. π^tox 2.558 to 7.831 and ϕ 0.431 to 1.149, all positive with t above 2.4. Holds.
- **2005 to 2011 (Tables IA.4.1, IA.4.3, IA.4.4, Figure IA.4.2).** 1,679 days from Thomson Reuters Tick History, best quotes and trades only, so no slope, no trade size and no EBS. Mean duration 0.783 s for all opportunities, 0.885 s toxic and 0.726 s nontoxic, with the lowest daily mean at 0.150 s. ϕ averages 0.405 and π^tox 0.800, which match the main text. OLS only, no instrument. ϕ is positive on all three measures (1.330, t 7.06, on price impact, as quoted). π^tox is significant only for the quoted spread (0.530, t 3.97). Split into its two parts, ϕ's surprise part is negative and insignificant on all three measures (−0.010 to −0.289) and all of the effect sits in the expected part (4.051 to 5.858). Durations are shorter when ϕ is higher (−0.708, t −9.75 for toxic). Both effects are weaker in the crisis dummy months, as the text says.
- **Figure IA.4.2.** Read off the plot, so rough. π^tox sits around 0.8 to 0.95 from 2005 to 2009, then falls to about 0.6 to 0.7 in 2010 and to about 0.3 to 0.55 by late 2011. ϕ dips to about 0.2 in early 2007. The mean of 0.800 hides that fall.

Slips and inconsistencies in the Internet Appendix
- The main text says the depth effect "is statistically significant only for π^tox" (p. 1087). In Table IA.3.3 ϕ has t −2.25, so it's significant at 5% too.
- The main text says results with five minute price impacts "are identical" to the one minute ones (p. 1087). In Table IA.3.4 ϕ drops to 0.307 with t 1.72, not significant at 5%, and π^tox rises from 2.223 to 3.395. Same signs, not identical.
- In Table IA.3.2 the adjusted R² row of Panel D (price impact) is 10.2%, 46.0%, 9.5%, 47.8%, 10.0%, 46.5%, exactly the row of Panel C (slope). The coefficients differ, so one of the two rows is probably copied.
- Table IA.1.2 marks a correlation of 0.02 between π^tox and the GBP/USD spread as significant at 1%, and −0.05 as significant at 10%. With 483 days, 0.02 can't be significant at 1% (that needs about 0.12) and 0.05 falls short of 10% (about 0.075). Its caption also defines duration^all as the duration of toxic opportunities.
- Table IA.4.3 marks −0.25 between ϕ and π^nontox with one star. On 1,679 days that would clear 1% easily. The caption also describes a slope variable and a last line of EBS correlations, and neither is in the table, as there is no slope or EBS data for 2005 to 2011.
- Table IA.4.4's caption writes the regression with trsize and illiq^EBS, and Panel C's with AD. Trade size and EBS aren't in the 2005 to 2011 data by the appendix's own account, and AD is one for the whole sample. None of the three appears in the table. Panel B is titled the 2007 to 2008 crisis while the dummy covers September 2008 to June 2009, and the main text says 2008 to 2009.
- Table IA.3.5 describes log(nrarb^tox) as the log count of "toxic and non-toxic" opportunities. Panel A has 1,413 observations and Panel B 1,449, with no reason given. The slope column's second stage adjusted R² is 11.8% against 58% to 82% for the other three, which looks odd but I can't check it.
- Volatility is from one minute returns in the Table IA.1.1 caption and from five minute returns in every other caption and in the main text.
- Equation numbers drift. IA.2 says it estimates eq. (25) with OLS where the main text says (24) (p. 1081). The Table IA.3.2 caption gives Panels A to C as eq. (25) and Panel D as eq. (26), but Panel D is price impact and Panel E is durations.
- The hourly captions (IA.3.1) still define ϕ against "arbitrage opportunities on this day" and trade size "on day t".
- Table IA.4.1 also points profit to "Section 3.2", the same mislabel as the main Table 2.
- On the open "40%" claim (p. 1081). The average one minute price impact is now readable, 0.532 to 1.163 bps across the three pairs (Table IA.1.1). 0.0257 bps is about 2% to 5% of that, so the 40% doesn't reconcile against the price impact either.

## Slips and inconsistencies I found (article)
- Footnote 20 (p. 1066) gives λ* + γ* = ϕα(σ − S*)/(c_A + c_X)². Adding (15) and (16) gives ϕα(σ − S*)/(c_A + c_X), without the square. The claim in the footnote, that speeds go to infinity as both costs go to zero, holds either way.
- In (A7) (p. 1091) the second term of h(ρ) is printed as (1 − α(2ϕ − 1))(2 + ρ)/ρ. Substituting (A6) into (A5) gives (1 + ρ)/ρ there. Both versions fall in ρ, so Implication 3 stands.
- Equation (23) is right but the sentence before it (p. 1074) says the count of toxic opportunities ending in a trade is divided by "the total number of arbitrage opportunities on day t". The formula and every later caption divide by the toxic ones.
- After equation (26) (p. 1082) the text says Implications 3 and 4 predict c1 and c2 "should be strictly positive". Both implications predict shorter durations, so negative, which is what Table 4 finds and how the text reads the result a page later. The same paragraph calls them c1 and c2 while the Table 4 caption and the text after it call them a1 and a2, and the caption writes the pair effect as c_i in the equation and ω_i in the prose.
- The counts don't line up. 83,488 toxic opportunities over 485 days is about 172 a day, not the "about 112 per day" on p. 1057. Table 2's daily means, 112 toxic and 108 nontoxic, add to 220 a day, or about 106,700 over 485 days, against 172,044 in total. Adding up the hourly bars in Figure 2B gives about 113 toxic and 106 nontoxic a day, so the daily means agree with the figure and it's the totals I can't reconcile. Maybe the totals include something the daily series drops, but the paper doesn't say.
- On p. 1088, 68,053 toxic opportunities is called 40.13% of all. Against 172,044 it is 39.56%. 40.13% would need about 169,600 opportunities.
- On p. 1081, a 0.06 rise in ϕ gives 0.428 × 0.06 = 0.0257 bps of extra price impact, which the text calls "about 40% of the average quoted spread". With quoted spreads of 1 to 3 bps (p. 1075) it is closer to 1%. The comparison might have been meant against the average price impact, which is only in the Internet Appendix, so I can't tell.
- α = 6.5% is read as "one arbitrage opportunity every twenty trades" (p. 1074). 1/0.065 is about 15.
- The $131,319 figure (p. 1081) reproduces exactly (I get $131,318.95) once the daily trade counts "4.751, 2.399 and 2.876" are read as thousands, which they must be.
- π^tox is 0.631 in Table 2 and "63.5%" for the same 2003 to 2004 sample on p. 1089.
- The Table 2 caption says profit is "calculated as explained in Section 3.2". Section 3.2 is about durations. The profit filter is in Section 2.2, equations (20) and (21).
- The text on p. 1085 says the four added adverse selection measures are "in general" positively related to illiquidity. In the second stage columns of Table 5, the forecast dispersion measure is negative in all four, order imbalance is two and two, and only the macro dummy and VPIN are positive throughout. None is significant at 5%, which the text does say.
- The 6.7% drop in duration (p. 1083) is the log coefficient read as a percentage. Exactly it is 6.5%, about 111 ms rather than 115. The paper's footnote 30 explains the approximation, so this is small.
- A few reference entries don't match the papers as I know them, though I didn't look each one up. Chaboud et al. (2014) is given as Journal of Finance volume 65 (I believe 69), Foucault, Hombert and Rosu (2016) as volume 61 (I believe 71), Gagnon and Karolyi (2010) as JFE volume 53, Gromb and Vayanos (2010) as Annual Review volume 98, Copeland and Galai (1983) has the first initials swapped, and Budish et al. list "E. Cramton". The arbitrageur also switches between she and he on p. 1061.

## What it means for my work (my own inference)
- It doesn't test the Moallemi and Sağlam closed form and doesn't cite Moallemi and Sağlam. The Internet Appendix doesn't change that. There is no √Δt and no fixed delay anywhere in it. My "no direct test found in my search" stands.
- The cost of being slow here has a different shape from the one I'm testing. In Moallemi and Sağlam the cost comes from the price drifting while my order is in flight, so it grows like σ√Δt. Here the cost is losing a race for an opportunity that dies at some rate. If lifetimes were roughly exponential with mean m, an order arriving Δ late would still find the opportunity with probability about e^(−Δ/m), a hazard shape rather than a square root. That is a guess from their model, not something they measured, and their Table 2 gives only means and quartiles of durations, not the distribution. The Internet Appendix doesn't add a duration distribution either, only daily means and their spread across days, so the shape is still untested from their data. Still, it is a reason to keep in mind that a delay curve for a strategy that chases short lived gaps might not look like √Δt at all. I'll raise it when the 02 prereg draft is next revised and not adopt it here.
- The passive leg of 02 is dealer X in this model. Whether my resting order gets picked off after a move depends on how fast others are relative to me. A replay of the book holds everyone else's timing fixed, so it can't show how picking off risk changes as I get slower. Same limit as the one I took from Menkveld and Zoican, from the other side.
- The numbers give a sense of scale. Races of about 1.5 s on Reuters in 2003 to 2004 and 783 ms in 2005 to 2011, with 10 ms stamps. That is far slower than the 1 ms end of my grid, so their durations say nothing direct about crypto or Nasdaq today.
- The ϕ idea, splitting moves into ones that stick and ones that revert, could help me read the passive leg results later (does my delay cost more after moves that stick). That would be exploratory and is not in the plan.
- No change to the 02 plan.

## Used in
02 literature check (no preregistration yet), as the race between a stale quote and a faster taker.

## Open questions
- Read the Internet Appendix. Done 2026-12-02, see above.
- Which month fixed effects were used. Table IA.3.6 shows calendar month of the year in its forecasting regression. The main tables don't print theirs, so it's very likely but not shown for them.
- Can the 172,044 total be squared with Table 2's daily counts? Not from the article alone.
