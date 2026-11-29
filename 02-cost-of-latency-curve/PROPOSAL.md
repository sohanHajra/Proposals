SOHAN HAJRA RESEARCH PROPOSAL / NOVEMBER 2026

# Cost of Latency Curve
A question about whether one ratio explains what delay costs

**The question.** Does the cost of latency for a limit order on real order books fall on one curve against the price move over the delay divided by the spread, as Moallemi and Sağlam (2013) predict?

### 01 The idea
Moallemi and Sağlam model a trader who works a limit order and can only reprice after a delay. Pricing on stale information forces the trader to shade the price, and that shading is the cost of latency. Their closed form says the cost, as a share of the cost of immediacy, depends on one ratio, r = σ√Δt/δ, the typical price move over the delay against the spread.

If that is right, very different assets and delays should land on the same curve once you know r. A thin crypto book at 500 ms and a deep stock at 10 ms would be directly comparable. I want to see whether real books behave that way, and where they stop.

### 02 How I would start
First I would check that the question can be asked at all. The formula only applies when r is below about 0.40, and I expected Bitcoin to sit far above that. So before writing anything down I would measure r for every crypto perpetual on a couple of free days and see whether enough of them fall in range.

Then I would replay their trader through real books. The trader sells one unit within a few seconds, reprices every Δt using their own pricing rule, and crosses at the end if unfilled. I would compare the measured cost with their closed form where it applies, and with their dynamic programme everywhere else. Crypto perpetuals give the thin end of the range. Nasdaq stocks give deep books with small r, which separates r from how thin a book is.

The symbols would be drawn by a written rule, the tests and pass rules committed before any test day is opened, and the queue rules from 01 used as stress tests, since their model has no queue.

### 03 What I would look for
I would look for three things. First, whether the measured cost matches the predicted cost in size. Second, whether r alone explains it, or whether depth and activity still matter once r is known. Third, whether cost grows with delay at the predicted rate, a little slower than a square root. If the curve holds, it gives a simple way to compare the value of speed across markets. If it breaks, where it breaks says which part of their model real books violate, such as races, queues or adverse selection.

*This is a question I would like to explore. The feasibility check is done, but I have not run the test.*

### 04 What led me to this question
**From Signal to Fill (01 and 01.b):** Measuring what delay costs on BTCUSDT showed me that the answer depends heavily on the kind of order and the state of the book, and left me wanting a theory that says when delay should matter. [01-signal-to-fill](../01-signal-to-fill/)

**Reading Moallemi and Sağlam for 01:** Their paper gave a closed form I couldn't find tested against real books, and my BTCUSDT data sat outside its range. [library note](../library/moallemi-saglam-2013-cost-of-latency.md)

**UIUC / B.S. MATHEMATICS & COMPUTER SCIENCE** linkedin.com/in/sohan-hajra | github.com/sohanHajra | sohanhajra.github.io | sohancollege27@gmail.com
