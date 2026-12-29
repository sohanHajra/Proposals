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
