"""Where my resting order sits in the queue at its price, under three cancel rules, as in 01's passive leg
(01-signal-to-fill/src/s2f/passive.py). A is the quantity ahead of me, B the quantity behind.

  front  cancels remove the oldest quantity first
  random a cancel is one lump placed uniformly inside the queue
  back   cancels remove the newest quantity first

Plain scalar functions, so the replay can compile them as they are.
"""

FRONT, RANDOM, BACK = 0, 1, 2
RULES = ("front", "random", "back")


def level_change(A, B, qobs, rule, u):
    """The displayed size at my price is now qobs. Growth joins behind me; a drop is a cancel split by the
    rule. u is a uniform draw in [0, 1), used by the random rule only when the cancel is less than the queue.
    Returns the new A and B."""
    Q = A + B
    d = qobs - Q
    if d > 0:
        return A, B + d
    if d == 0:
        return A, B
    c = min(-d, Q)
    if rule == FRONT:
        a_cut = min(A, c)
    elif rule == BACK:
        a_cut = max(0.0, c - B)
    elif c >= Q:
        a_cut = A
    else:
        x = u * (Q - c)
        a_cut = max(0.0, min(A, x + c) - x)
    return A - a_cut, max(0.0, B - (c - a_cut))


def needs_draw(A, B, qobs, rule):
    """Whether level_change will use u, so a seeded stream is spent the same way 01 spent it."""
    return rule == RANDOM and 0 < qobs < A + B


def trade_at_price(A, q, left):
    """A trade of size q at my price. It eats the queue ahead first and the rest fills me, up to left.
    The rest past my order would come out of the queue behind me, which, as in 01, isn't tracked here.
    Returns the new A and the amount filled."""
    take = min(A, q)
    return A - take, min(q - take, left)
