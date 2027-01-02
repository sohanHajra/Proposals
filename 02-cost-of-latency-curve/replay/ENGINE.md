# The replay engine

Written 2026-12-28 before the engine produced any result. It turns the trader in the preregistration draft into code. Where the draft is silent the choice is mine and marked as such.

## Episodes

- One unit to sell within T = 10 s. Episodes start every 30 s from 00:00 UTC, at most 2,880 per symbol day, and never overlap.
- An episode is skipped and counted if its starting book has no bid, no ask, or a bid at or above the ask.
- Value is the average sale price minus the starting bid b0.
- One unit (decided 2026-12-28). For crypto it is the smallest order Binance accepts, the larger of the minimum quantity and the minimum notional over the 00:00 UTC mid, rounded up to the step size, fixed per symbol day before replay from the exchange information read on 2026-12-28. For equities it is one share.

## The traders

- Cross. Sells at t0 by walking the bids.
- Zero latency. A limit at bid plus δ, rounded down to the tick, repriced after every book change. A new price joins the back of its queue; the same price keeps its place.
- Latency Δt. Decision i reads the bid at t0 + iΔt, prices a limit at that bid plus u_i (rounded down) with u_i from the dynamic programme for the symbol day's σ, δ, μ and Δt (rule A, Section 3 counting by default, Figure 6 selectable), and lands at t0 + (i + 1)Δt, replacing the order before it. A premium of +∞ pulls the order for that slot; −∞ is a market order. The last decision is a market order landing at T (Section 3) or T + Δt (Figure 6).
- Horizon. Anything unsold at the end walks the bids. This is the stated departure from Rojček and Ziegler.

## On arrival

- At or below the best bid the order is marketable. Walk the book (primary) sells into the bids down to its limit and rests the rest; fill at limit (sensitivity) fills the whole unit at its limit.
- Otherwise it rests, behind the size the book shows at that price when it lands.

## Resting fills

- A buy trade above the order's price fills what is left at the order's limit.
- A buy trade at its price eats the queue ahead first, under the front, random and back rules in replay/queues.py, the same arithmetic as 01's passive leg. Size changes at that price move the queue under the same rules.
- Trades only fill a resting order (primary, decided 2026-12-28), since μ counts taker orders. The bid_through switch also fills it at its limit when the bid rises to or through it with no trade, as a real matching engine would; reported in full beside the primary in every table.

## Timing within a timestamp

Trades come first, then book updates, as in 01. An action at time a sees every event at or before a, so an order landing at a is filled only by trades after a, and the order it replaces keeps the trades at a.

## Results

One file per symbol day, and the engine refuses to run if it exists. It holds every episode's value for every delay, queue rule and arrival rule, the skipped count, and the inputs and code commit. LC = (V(0) − V(Δt)) / (V(0) − V(cross)), with V(0) under the same queue rule.

## Status

engine.py is plain Python, for simulated books and short real windows. A compiled version for whole days comes next and must give the same values on the same events before it is used.

## Change on 2027-01-01, set after a look, episodes every 10 s

Appended on 2027-01-01. The text above is unchanged and still describes the engine, apart from the spacing of episodes below.

- What changed. Episodes start every 10<!--nc--> s from 00:00 UTC instead of every 30<!--nc--> s, at most 8,640<!--nc--> per symbol day instead of 2,880<!--nc-->. T stays 10<!--nc--> s, so each episode's horizon ends when the next one starts and no two horizons overlap. Under Section 3 counting, which the replay uses, the last decision is a market order landing at T, the next episode's start. The two traders are separate and neither order changes the replayed book, so they don't interact. Under Figure 6 counting the last decision lands at T + Δt, inside the next episode's first Δt, which again changes no book. Everything else in this file holds.
- How it runs. The compiled engine holds one episode at a time and keeps it open until T plus the longest delay plus 1<!--nc--> µs, so it refuses episodes 10<!--nc--> s apart. No engine code changes for this. real_day.py runs the day as three 30<!--nc--> s grids offset by 0<!--nc-->, 10<!--nc--> and 20<!--nc--> s, each its own run of the compiled engine fed the same events, and puts the values back in time order. The 0<!--nc--> s grid is the old 30<!--nc--> s grid with the same random queue seed, so its values equal the 30<!--nc--> s values exactly. The 10<!--nc--> and 20<!--nc--> s grids take the seeds (20261128<!--nc-->, 10<!--nc-->) and (20261128<!--nc-->, 20<!--nc-->), so their random queue draws don't repeat those of the 0<!--nc--> s grid.
- Why. The noise floor in the preregistration draft failed on the build days. The episode bootstrap of 2027-01-01 (results/bootstrap_v2) found model LC under twice the day's SE on more than half of the 75<!--c:r2.kept--> kept days at 4<!--nc--> of the 6<!--nc--> delays, 1<!--nc--> to 100<!--nc--> ms. From 1<!--nc--> to 500<!--nc--> ms the counts were 70<!--c:bs.k.1.n2se-->, 55<!--c:bs.k.10.n2se-->, 45<!--c:bs.k.50.n2se-->, 44<!--c:bs.k.100.n2se-->, 35<!--c:bs.k.250.n2se--> and 29<!--c:bs.k.500.n2se-->. The block bootstrap check the same day (results/bootstrap_block_v2) found every delay failing with 1<!--nc--> h blocks, 70<!--c:bb.b120.k.1.n2se-->, 60<!--c:bb.b120.k.10.n2se-->, 50<!--c:bb.b120.k.50.n2se-->, 47<!--c:bb.b120.k.100.n2se-->, 40<!--c:bb.b120.k.250.n2se--> and 39<!--c:bb.b120.k.500.n2se--> of 75<!--c:r2.kept-->. The draft says the horizon or the episode count changes before the lock when most delays fail. The horizon is the paper's Goldman calibration, T = 10<!--nc--> s, and changing it changes what is measured, so the episode count changes. More episodes on the same days change only how precisely LC is measured.
- The look that came before it. Both bootstraps above, on build days only, on 2027-01-01, after the one replay under the 2026-12-31 rules (results/replay_v2). No test day has been opened.
- Results that ran under the old rule, episodes every 30<!--nc--> s. results/replay, results/replay_timing, results/diag_1ms, results/replay_v2 with data/replay_values_v2, results/bootstrap_v2, results/bootstrap_block_v2 and results/explore_neg_lc_v2. They stay on disk as they are, keep their 30<!--nc--> s label and stay cited. results/recovery didn't use this grid. It ran on books simulated from the model, 20,000<!--nc--> episodes per point and delay, each drawn on its own and started 20<!--nc--> s apart (recovery.py), so this change doesn't touch it.
- Guards against bias. The change is justified only by precision, the bootstrap SE and the noise floor count, and never by whether measured LC moves toward the model or away from it. The 10<!--nc--> s grid holds from 2027-01-01 whatever the rerun shows. There is no return to 30<!--nc--> s if results look worse, and no further change to the grid or the horizon without Sohan's explicit go. LC values from the rerun are reported and decide nothing. LC on build days is evidence for the design only, never for H1, H2 or H3. Every 30<!--nc--> s result stays on disk and stays cited, and nothing is written over.
