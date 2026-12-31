# Stress tests for 02

Ways the work could fool me, each written down before the run it is about, with the guard I set against it. Sections are dated and never rewritten. If a guard turns out wrong, a later dated section says so and why.

## 2026-12-30 · before the 1 ms diagnostic and before reading any build number as a result

Written after the 120<!--c:rp.days--> build symbol days ran (3ae9d4b) and before any diagnostic. Nothing below has been run. Only the drawn symbols' build day files for 2026-10-01 and 2026-11-01 have been opened. No held out, forward or test day has been downloaded or opened.

### a. The 1 ms gap could be chased until the replay agrees with the model

On the 75<!--c:rp.kept--> days where V(0) is above V(cross), measured LC at 1 ms has a median of 0.23<!--c:rp.kept.1.meas--> against a model median of 0.024<!--c:rp.kept.1.model--> (front, walk the book, trades only fills). A gap that size points at the replay, and the risk is that I keep looking until it closes and call that a fix. So the checks, the order they run in and when they stop are fixed here.

**The checks.** Each one measures a mechanism directly. None of them reads LC. They run in this order, once each, on the 120 drawn build symbol days and on hand built books, and on nothing else.

1. *Tick rounding of the premium.* engine.py rounds both the zero latency trader's δ and the delayed trader's premium u down to the tick, separately. Count, per symbol day and delay, the decisions where the delayed price sits below the zero latency price at the same bid, and by how many ticks. The 10<!--c:rp.zeroprem.1--> days where the 1 ms premium rounds to zero ticks are part of this count.
2. *Queue place when the delayed trader relands at the same price.* In engine.py `land` clears the order and `rest` puts the new one behind the whole displayed size, even when its price is the one it already had. The zero latency trader keeps its place at an unchanged price. ENGINE.md says the delayed trader's order replaces the one before it and doesn't say which way. At 1 ms that is 10,000 relandings an episode. Count same price relandings per episode and the queue ahead of the delayed and zero latency orders when each fills.
3. *Back of the ask queue.* The zero latency order sits one tick above the bid on 73<!--c:rp.onetick--> of the 120 days, which on a one tick book is the back of the ask queue, and it goes back there each time it reprices. Measure how its fills line up with the ask level clearing and with the mid move that follows, against the delayed trader's. If this turns out to be how a real queue behaves rather than a slip in the code, it is a finding about the market, written up as one, and not something to change.
4. *Trades and book updates within and across timestamps.* Trades and level updates come from two streams, both stamped with local_timestamp, and within a timestamp trades go first. One fill can show up as a size drop at my price, which the queue rule treats as a cancel, and again as a trade that eats the queue ahead, so the queue ahead can shrink twice. A trade can also arrive before the book shows its level. Using the exchange timestamp the trades files carry, count trades at the ask with a matching size drop at that price within 10 ms either side, and how often each comes first.
5. *Opening snapshot and any later snapshot.* The book clears whenever a new snapshot starts. Count snapshots after the opening one per symbol day, whether any falls inside an episode, and whether any trader rests or reprices on a half built book. The first episode of every day is already skipped for this reason and stays skipped.
6. *Zero ticks handled differently by the two traders.* With δ under one tick the zero latency trader rests at the bid, since `rest` doesn't check whether a price is marketable, while the delayed trader at zero ticks lands marketable and sells at once. Count symbol days and decisions where either happens.
7. *The horizon.* Check on hand built books that the delayed trader's last market order lands at T under Section 3 counting at every delay, the same moment the zero latency trader and the repricing arm walk the bids.
8. *Stale landings.* Count, at each delay, the delayed trader's orders that land at or below the bid and sell on arrival. This is the latency cost the study is after, so it is measured, not changed. It shows how much of the 1 ms gap comes from arrival.
9. *Size of the denominator.* V(0) − V(cross) in ticks per symbol day. LC is a ratio, and a day where the two differ by a small part of a tick gives a large LC from a small value gap. This changes no number. It shows how to read the ratios (see b).
10. *The model with the replay's rounding.* Beside the registered model LC, the solver's LC with premia rounded down to the tick as the replay does, for the same σ, δ and μ. Labelled as a comparison set after a look. The registered model value stays the yardstick.

**Stop rule.** Each check runs once, in the order above, on the build days only. No check is added to this round after a look. A new suspect gets a dated line here marked as found after a look, and it can be run once with an exploratory label, or left for the report. When the ten are done I stop and report whatever gap remains, without a second round of hunting on the same days. Planned for 2026-12-31 to 2027-01-02, before the bootstrap.

**When a fix counts.** Only when all of these hold.
- It names the mechanism, with a line pointing to the code.
- It comes with a test on simulated or hand built books that fails before the fix and passes after, committed with the fix.
- It applies the same way to every trader it touches, and the plain and compiled engines still agree bit for bit.
- It is chosen from the checks, never from where LC lands. All accepted fixes go in first, then the 120 build days are replayed once into a new results folder, and that LC is reported whichever way it moves.

**Logged either way.** Every variant tried goes in the notebook with its commit, its settings and its numbers, the ones that make the gap wider included. The existing results/replay files stay as they are. A fix that changes an engine rule is written as a departure from ENGINE.md in the replay README. ENGINE.md isn't edited.

**If the gap stays.** It is reported as a finding about the replay or as a limit of the model, with what the checks did and didn't rule out. It isn't tuned away.

### b. Leaving out days where quoting doesn't beat crossing flatters the ratio

On 45<!--c:rp.v0.front--> symbol days under front (48<!--c:rp.v0.back--> under random and back) V(0) is at or below V(cross), so LC has no positive denominator. Leaving them out of the LC ratio means the ratio only describes days where quoting beats crossing.

*Guard.* Every table gives the raw value gaps in ticks, V(0) − V(cross) and V(0) − V(Δt), on all 120 build symbol days and on every locked day, beside the LC on the days where it is defined. Every table also states how many days were left out of the ratio, per queue and fill rule. The cut is at or below, with no margin.

### c. Two rules were set after seeing build day results

The rule for days with V(0) at or below V(cross) (their own count, value gaps in ticks, out of the LC ratio) and the rule for zero tick premia (floor rounding kept, the 10<!--c:rp.zeroprem.1--> days at 1 ms flagged) were set on 2026-12-30, after the build day replay.

*Guard.* Both carry the label set after a look on build days, 2026-12-30, wherever they appear. They are fixed before the lock and not changed after it. No held out or forward data has been opened, so neither rule was set with the data it will be applied to.

### d. Floor rounding pulls the premium down at short delays

Rounding down to the tick lowers the delayed trader's price, most at short delays where the premium is close to δ, and that raises measured LC there.

*Guard.* Kept as written in ENGINE.md, not corrected. Zero tick premia are flagged and counted in every table, at every delay. Check 1 above measures how often the rounding moves a price.

### e. Per episode values kept outside git depart from ENGINE.md

ENGINE.md says each results file holds every episode's value. The values and full premia for the build days sit in data/replay_values instead, about 21<!--nc--> MB compressed.

*Guard.* Logged as a departure in the replay README. Each results file keeps the SHA256 of its values file, so a changed file shows. To rebuild, check out the commit stamped in the results file and run `.venv/bin/python real_day.py DAY --raw RAW --out NEW --values NEW_VALUES` from replay/, with RAW the folder holding that day's files as listed in the manifest. It refuses to start on uncommitted code or to write over a file, so the rebuild goes to fresh folders, and its values files are checked against the stored hashes.

### f. Overfitting in the rest of Phase 2

*Guard.* No parameter, window, rule or sample changes after a look unless it carries a dated exploratory label. Every spec tried is reported, not only the ones that look good. Build days are for building and checking code. Test days run once, through the test day runner, after the lock.
