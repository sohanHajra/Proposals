# DepthFeed (2026), What a $1,000 order really costs on Polymarket's short crypto contracts

## Citation
DepthFeed (2026). *What a $1,000 order really costs on Polymarket's short crypto contracts*. Version 1.0, published 23 December 2026, data from 24 November to 22 December 2026. https://depthfeed.com/studies/polymarket-1000-dollar-order, opened 2026-12-29.

DepthFeed sells recorded order book data for prediction markets, the kind this study uses, and the page says so at the bottom. It is run by a company called VCorp and says it isn't affiliated with Polymarket. No person is named as author. There is no DOI, no preprint and no peer review. So this is a vendor study, grey literature, and partly an advert for the data. I cite it as that and nothing more.

## Reading depth
I read the whole web page on 2026-12-29, every table under "Show the numbers", the method list and the limits. I downloaded the seven results CSVs, the analysis script `analyze.py` and the query `extract_day.sql` from links on the page and read the script and the query line by line. I also read Polymarket's fee page, which the study takes its fees from, and DepthFeed's press page and its plain text product summary for how the books are recorded.

What I checked. Every number on the page against the CSVs (all match to rounding, including the 44.4% and 45.6% of Dogecoin and BNB orders that don't fit, the $46 against $32 by half month, the $54 and $36 hours in 5 minute bitcoin and the clock test p values). The orders in `by_contract_type.csv` sum to 280,006, which is 140,003 moments times two. The fee in the script is the formula on Polymarket's page, shares times rate times p(1 − p), with 0.05 for bitcoin 5 and 15 minute contracts and 0.01 for the rest, and the page still read that way when I opened it. The book walk in the query buys level by level until the money runs out, which is right if the asks come sorted from the best price.

What I couldn't check. Anything that needs the books. The query reads an internal table, `book_minute`, and the books themselves are sold under a licence for internal use with no redistribution. I didn't buy any, so I haven't rerun a single number. Two files the script writes, `summary.json` and `robustness.csv`, aren't posted, so the counts of books dropped as one sided, crossed, too wide or already decided are only partly on the page. I didn't open the two papers the study cites as related work (Dubach, arXiv 2610.06412, and Saguillo, Jörnell and Perez, arXiv 2612.35574), or DepthFeed's other liquidity benchmark page.

## What it does
For every 5 minute, 15 minute and 1 hour Up/Down contract on seven coins (bitcoin, ether, Solana, XRP, Dogecoin, BNB, Hyperliquid), take the last full book recorded in three fixed minutes of each contract (1, 2, 3 for 5 minute ones, 4, 8, 12 for 15 minute, 15, 30, 45 for hourly). Keep it only if both sides have orders, the book isn't crossed, the spread is at most 50 cents and the mid sits between 10 and 90 cents. Then buy $100, $1,000 and $10,000 of each outcome from the cheapest ask up, and call the cost the money paid minus the shares' value at the mid. If the whole displayed side is worth less than the order, the order "does not fit" and counts as dearer than any that fit, so it stays in the median. Medians are reported, with 95% ranges from redrawing whole days 2,000 times for three coins by hour, and a clock test that rotates each day by a random number of hours 1,000 times.

## Method, as far as the page and code say
- *Books:* Polymarket's books come in by a websocket feed, per DepthFeed's product summary, and the study uses one snapshot per contract minute, the latest in that minute. How often the feed captures a book, and whether `book_minute` is captures only or carries a book forward, isn't said for this study. The query pulls the book's own timestamp but the script never uses it, so nothing checks how old the book is within the minute. The press page says part of the archive comes from pmxt under CC BY 4.0, and the study doesn't say which days or contracts came from where.
- *Both outcomes from one book:* The query takes one token's book and prices the other outcome by turning its bids into asks at 1 − p. That rests on the two books being mirrors, which as I understand Polymarket's matching they are, but the study doesn't show it and I didn't check it.
- *The order:* One market order sent at once, at a delay of zero, against what was on display. No queue, no race, no refill, no other trader reacting, and no latency of any kind. The page says this plainly under its limits.
- *Cost:* Against the mid, not against any fair value of the contract. So it includes the half spread. My rough arithmetic, not in the study: at a 1 cent spread and a price near 50 cents, $1,000 buys about 2,000 shares and the half spread alone is about $10 of bitcoin's $38.
- *Fees:* Added separately, at the share weighted average price rather than level by level, from Polymarket's fee page read 2026-12-23. Taker rebates aren't counted.
- *Statistics:* No interval on the headline medians by coin. The two orders from one moment are two sides of the same book and the three moments of one contract follow each other, so orders aren't independent. The day bootstrap and the clock test respect that, and the study reads its own clock results carefully (it sets aside ether's gap because the two halves of the month disagree).

## The headline claims against the text and files
| Claim | Where | What the files say |
|---|---|---|
| Median $1,000 cost in 15 minute contracts $38 bitcoin, $92 ether, $265 Solana, $349 XRP, $741 Dogecoin, $763 BNB | Short version, first table | As stated, before fees. Bitcoin is $37.79, 3.8% of the order |
| Order larger than the whole book 44% Dogecoin, 46% BNB, 76% Hyperliquid | Short version | As stated for 15 minute contracts |
| Hour of day changes little for 15 minute bitcoin, gap about $8 | Clock section | Gap $8.32, clock test p 0.167 |
| "The same bitcoin order costs $32 four minutes after a contract opens and $58 at minute twelve" | Short version | The numbers match `by_moment.csv`, but it isn't the same set of orders. Only moments with the mid between 10 and 90 cents are kept, and their count falls from 5,168 orders at minute 4 to 1,764 at minute 12. The minute 12 orders are the contracts still close to even, so time to expiry and selection are mixed together |
| Fees about $24 on 15 minute bitcoin, $4 on ether | Cost section | Median fee $23.76 and $4.38 |
| Costs fell over the month, bitcoin $46 then $32 | Limits | As stated |

## Where the page says more than it measured
- The minute 4 against minute 12 line above. "The same order" is a different, selected sample at each minute.
- "Dearer" for orders that don't fit is a ranking choice. When over half don't fit the median isn't a cost at all, and the page shows "does not fit" there, which is honest, but the coin ranking at the bottom then mixes costs with fit rates.
- The page calls these books "recorded order books" without saying the capture rate behind each minute's snapshot.

## How it bears on my work
Different market (binary contracts paying $1 or nothing), different venue, a delay of zero throughout, and order sizes far above anything 01 or 02 sends. It measures the cost of immediacy for a large order, not the cost of latency. So it isn't evidence for or against any number in 01 or 02.

- *01 and 01.c.* The fill in both is a lookup of the recorded book at arrival with nothing in between applied and no impact, the same static walk as here. The difference is that 01 moves the arrival time and this study doesn't. Its limits (new offers may arrive a moment later, prices can change before an order lands) are what 01's delay grid puts a number on, for one Binance contract. Its "does not fit" share is the same kind of count as 01.c's report of how often five levels can't fill the order. Context only.
- *02.* Moallemi and Sağlam's cost of immediacy, the bottom of 02's LC ratio, is a crossing cost, and this is a crossing cost too, measured against the mid. But 02's unit is the smallest order an exchange accepts, so how deep a book is beyond the touch hardly enters 02, and nothing here carries over. The fall in fill rate and rise in cost toward expiry is a feature of contracts that end, which 02's assets don't. If anything it's a reminder that the replay walks a book with no refill, which ENGINE.md already says.
- *Citing it.* Only as a vendor study, for the descriptive point that short crypto contracts on Polymarket are thin outside bitcoin in late 2026. Never for a claim in 01 or 02.
