# DepthFeed (2026), What a $1,000 order really costs on Polymarket's short crypto contracts

## Citation
DepthFeed (2026). *What a $1,000 order really costs on Polymarket's short crypto contracts*. Version 1.0, published 23 December 2026, data from 24 November to 22 December 2026. https://depthfeed.com/studies/polymarket-1000-dollar-order, opened 2026-12-29.

DepthFeed sells the recorded prediction market books this study uses, and says so on the page. No author is named, and there is no DOI and no peer review. It is a vendor study and I cite it as that.

## Reading depth
I read the whole page, its seven results CSVs, the script `analyze.py` and the query `extract_day.sql`, and Polymarket's fee page. Every number on the page matches the CSVs to rounding, and the fee in the script is Polymarket's formula. I didn't buy the books, which are sold for internal use with no redistribution, so I reran nothing. I didn't open the two arXiv papers it cites (Dubach 2610.06412, Saguillo, Jörnell and Perez 2612.35574).

## Method
For 5 minute, 15 minute and hourly Up/Down contracts on seven coins, it takes the last book recorded in three fixed minutes of each contract and buys $100, $1,000 and $10,000 of each outcome from the best ask up, at zero delay, with no queue, refill or impact. Cost is money paid minus the shares' value at the mid, so it includes the half spread. Fees are added separately. Books are kept only when the mid sits between 10 and 90 cents. The capture rate behind each minute's snapshot isn't stated, and the book's own timestamp is pulled but never used. The second outcome is priced by mirroring the first book at 1 minus p, which the study doesn't check. Across 280,006 orders the median 15 minute $1,000 order costs $38 on bitcoin and $741 to $763 on Dogecoin and BNB, where 44% and 46% of orders exceed the whole displayed book.

## Where it says more than it measured
"The same bitcoin order costs $32 four minutes after a contract opens and $58 at minute twelve" compares different samples. Because of the mid filter, orders fall from 5,168 at minute 4 to 1,764 at minute 12, and the late ones are contracts still near even. Time to expiry and selection are mixed together.

## How it bears on my work
It measures the cost of immediacy for large orders on binary contracts at zero delay, not the cost of latency, so it bears on no number in 01 or 02. 01 uses the same static book walk but moves the arrival time, and 02 sends the smallest order an exchange accepts, so depth beyond the touch hardly enters. I'd cite it only for the descriptive point that Polymarket's short crypto books were thin outside bitcoin in late 2026.
