# The replay engine

Written 2026-12-28 before the engine has produced any result. It follows the trader in the preregistration draft and says how each rule turns into code. Where the draft is silent I say what the code does and mark it as my choice.

## Episodes

- One unit to sell within T = 10 s. Episodes start every 30 s on a clock grid from 00:00 UTC, so a symbol day has at most 2,880 of them. Since T plus the longest delay is under 30 s, episodes never overlap.
- An episode is skipped, and counted, if the book at its start has no bid, no ask, or a bid at or above the ask.
- Each episode is valued as the sale price minus the bid at its start, b0, per unit sold. With several fills the sale price is their average.
- The unit is a parameter of the engine (qty). What one unit is for each arm isn't in the draft yet. Decided 2026-12-28. For crypto one unit is the smallest order Binance would accept, the larger of the minimum quantity and the minimum notional divided by the mid at 00:00 UTC, rounded up to the step size, fixed per symbol day before replay, from the exchange information read on 2026-12-28. On most drawn contracts the minimum quantity alone sits below the notional floor. For equities one unit is one share.

## The traders

- Cross. Sells at t0 by walking the bids as they stand.
- Zero latency. A limit at bid plus δ, rounded down to the tick, placed at t0 and repriced after every timestamp that changes the book. A reprice to a new price joins the back of the queue there. A reprice to the same price keeps its place.
- Latency Δt. Decision i at t0 + iΔt reads the bid b_i and prices a limit at b_i + u_i, rounded down to the tick, with u_i from the dynamic programme for that symbol day's σ, δ, μ and Δt (rule A, Section 3 counting by default, Figure 6 selectable). Decision i lands at t0 + (i + 1)Δt and replaces the order before it. A premium of +∞ means no order for that slot, so the one before it is pulled and nothing rests. A premium of −∞ is a market order. The last decision is a market order landing at T under Section 3 counting, which is the horizon cross, and at T + Δt under Figure 6.
- The horizon. Any unit still unsold at the end is sold by walking the bids as they stand then. This is the stated departure from Rojček and Ziegler.

## On arrival

- An order that lands at or below the best bid is marketable. Under walk the book (primary) it sells into the bids as they stand, best first, down to its limit, and anything left rests at the limit. Under fill at limit (sensitivity) the whole unit fills at its own limit.
- Otherwise it rests at its price. The queue ahead of it is the size the book shows at that price on the ask side when it lands, zero if there is none.

## Resting fills and the queue

- A buy side trade above a resting order's price trades through it and fills what is left at the order's own limit.
- A buy side trade at the order's price eats the queue ahead first and the rest fills the order, under the front, random and back rules of replay/queues.py, the same arithmetic as 01's passive leg. Changes in the size shown at the order's price move the queue under the same rules.
- A bid that rises to or above a resting order with no trade doesn't fill it. That is how the draft reads, since only trades fill a resting order there. A real matching engine would have matched that buyer with my order at my price, so a switch (bid_through) fills the order at its limit in that case. Decided 2026-12-28. Trades only is the primary, since μ counts taker orders and so the replay counts the buyers the model counts. bid_through is reported in full beside it in every table.

## Order of events at one timestamp

Within one timestamp trades come first, then book updates, as in 01. A scheduled action at time a (an episode start, a decision, a landing, the horizon) sees every event with a timestamp at or before a. So an order that lands at a can only be filled by trades after a, and the order it replaces keeps the trades at a.

## Results

The engine writes one file per symbol day and refuses to run if that file exists. It holds every episode's value for every setting (delay, queue rule, arrival rule), the skipped episode count, and the inputs and code commit it ran with. LC is (V(0) − V(Δt)) / (V(0) − V(cross)) with V(0) taken under the same queue rule.

## What is built and what isn't

engine.py is a plain Python version, written to be read and tested. It is fine for books simulated from the model at the longer delays and for short real windows. A compiled version for whole real days comes next, and it has to give the same values as this one on the same events before it is used.
