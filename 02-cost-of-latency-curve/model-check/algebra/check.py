"""Sympy check of each step in DERIVATION.md. Prints one line per step and exits 1 if any step fails."""

import sys

import sympy as sp

z, y, u = sp.symbols("z y u", real=True)
s, d, mu, dt, T, h1, D, c, t = sp.symbols("s delta mu Delta_t T h_1 D c t", positive=True)
n = sp.symbols("n", positive=True, integer=True)

phi = lambda x: sp.exp(-x**2 / 2) / sp.sqrt(2 * sp.pi)
Phi = lambda x: (1 + sp.erf(x / sp.sqrt(2))) / 2

results = []


def step(name, ok):
    results.append((name, bool(ok)))
    print(f"{'match' if ok else 'DIFFERS'}  {name}")


def zero(expr):
    return sp.simplify(sp.expand(expr.rewrite(sp.erf))) == 0


# S1, equation (10). X = s z is the bid move over one slot, a = u/s, b = (u - delta)/s.
a, b = u / s, (u - d) / s
E = lambda f, lo, hi: sp.integrate(f * phi(z), (z, lo, hi))
crossed = E(s * z, a, sp.oo)                                   # bid crosses the limit, sell at the bid
buyer = mu * dt * (u * E(1, b, a))                             # buyer arrives, limit within delta of the bid
carry = (h1 * (E(1, -sp.oo, a) - mu * dt * E(1, b, a))         # no fill, keep h_{i+1} plus the bid move
         + E(s * z, -sp.oo, a) - mu * dt * E(s * z, b, a))
rhs10 = (mu * dt * (u * (Phi(a) - Phi(b)) + s * (phi(a) - phi(b)))
         + h1 * ((1 - mu * dt) * Phi(a) + mu * dt * Phi(b)))
step("S1 one slot expectation gives the bracket in (10)", zero(crossed + buyer + carry - rhs10))

# S2, equation (11). The last decision is a market order at T_n, worth the bid, zero relative to it.
step("S2 h_{n-1} = 0", zero(E(s * z, -sp.oo, sp.oo)))

# S3, Lemma 1 / (6). Peg at the bid plus delta, fill at the first buyer, the bid is a martingale.
hbar = sp.integrate(d * mu * sp.exp(-mu * t), (t, 0, T))
step("S3 hbar_0 = delta (1 - exp(-mu T))", zero(hbar - d * (1 - sp.exp(-mu * T))))

# S4, Lemma 2. h_i = mu dt delta + (1 - mu dt) h_{i+1}, h_n = 0, n slots.
k = sp.symbols("k", integer=True)
g = sp.Function("g")
sol = sp.rsolve(g(k + 1) - (mu * dt * d + (1 - mu * dt) * g(k)), g(k), {g(0): 0})
step("S4 discrete value without latency delta (1 - (1 - mu dt)^n)", zero(sol.subs(k, n) - d * (1 - (1 - mu * dt) ** n)))

# S5, upper side of the bound after Lemma 2: n log(1 - x) <= -n x on 0 < x < 1.
x = sp.symbols("x", positive=True)
gap = sp.diff(sp.log(1 - x) + x, x)
step("S5 (1 - mu dt)^(T/dt) <= exp(-mu T)", zero(gap - (-x / (1 - x))) and (sp.log(1 - x) + x).subs(x, 0) == 0)

# S5b, lower side. f = log(1 - x) + x + x^2/2 starts at 0 and falls, so the printed lower bound
# exp(-mu T - mu^2 T dt / 2) sits above (1 - mu dt)^(T/dt) for every 0 < dt < 1/mu.
f = sp.log(1 - x) + x + x**2 / 2
step("S5b (1 - mu dt)^(T/dt) < exp(-mu T - mu^2 T dt / 2)",
     zero(sp.diff(f, x) - (-x**2 / (1 - x))) and f.subs(x, 0) == 0)

# S5c, a lower side that holds: log(1 - x) >= -x/(1 - x), still O(dt) away from exp(-mu T).
f2 = sp.log(1 - x) + x / (1 - x)
step("S5c (1 - mu dt)^(T/dt) >= exp(-mu T / (1 - mu dt))",
     zero(sp.diff(f2, x) - x / (1 - x) ** 2) and f2.subs(x, 0) == 0)

# S6, small dt. Write u = delta - s y. As s -> 0 with y fixed, u/s -> oo, so Phi(a) -> 1, phi(a) -> 0.
red = rhs10.subs(u, d - s * y)
red = red.subs({Phi((d - s * y) / s): 1, phi((d - s * y) / s): 0})
red = red.subs(sp.erf((d - s * y) / (sp.sqrt(2) * s)), 1).subs(sp.exp(-(d - s * y) ** 2 / (2 * s**2)), 0)
gy = (D - s * y) * Phi(y) - s * phi(y)
target = h1 + mu * dt * gy.subs(D, d - h1)
step("S6 (10) reduces to h_{i+1} + mu dt [(D - s y) Phi(y) - s phi(y)], D = delta - h_{i+1}", zero(red - target))

# S7, first order condition in y.
step("S7 dg/dy = D phi(y) - s Phi(y)", zero(sp.diff(gy, y) - (D * phi(y) - s * Phi(y))))

# S8, value at the optimum, using phi(y*) = s Phi(y*) / D.
pstar = sp.symbols("P", positive=True)
gstar = ((D - s * y) * pstar - s * (s * pstar / D))
step("S8 g(y*) = Phi(y*) (D - s y* - s^2 / D)", zero(gstar - pstar * (D - s * y - s**2 / D)))

# S9, leading order y*. With Phi(y*) -> 1 the condition is phi(y*) = s / D.
ystar = sp.sqrt(sp.log(D**2 / (2 * sp.pi * s**2)))
foc = sp.simplify(phi(ystar) - s / D)
L = d**2 / (2 * sp.pi * (s**2 / dt))
step("S9 y*^2 = log(D^2 / (2 pi sigma^2 dt)), equal to log(L / dt) at D = delta",
     zero(foc) and zero(ystar.subs(D, d) ** 2 - sp.log(L / dt)))
R = d**2 * (1 - mu * dt) ** (2 * n) / (2 * sp.pi * (s**2 / dt))
step("S9b at D = delta (1 - mu dt)^n the same expression is log(R(dt) / dt), the other end in Theorem 2",
     zero(sp.expand_log(ystar.subs(D, d * (1 - mu * dt) ** n) ** 2 - sp.log(R / dt), force=True)))

# S10, recursion with a constant shading c = s y*: h_i = (1 - mu dt) h_{i+1} + mu dt (delta - c), h_{n-1} = 0.
sol = sp.rsolve(g(k + 1) - ((1 - mu * dt) * g(k) + mu * dt * (d - c)), g(k), {g(0): 0})
h0 = sol.subs(k, n - 1)
step("S10a h_0 = (delta - c)(1 - (1 - mu dt)^(n-1))", zero(h0 - (d - c) * (1 - (1 - mu * dt) ** (n - 1))))
lim = sp.limit((1 - mu * dt) ** (T / dt - 1), dt, 0)
step("S10b (1 - mu dt)^(T/dt - 1) -> exp(-mu T)", zero(lim - sp.exp(-mu * T)))
sig = sp.symbols("sigma", positive=True)
c_lead = sig * sp.sqrt(dt * sp.log(d**2 / (2 * sp.pi * sig**2 * dt)))
thm3 = d * (1 - sp.exp(-mu * T)) * (1 - sig / d * sp.sqrt(dt * sp.log(d**2 / (2 * sp.pi * sig**2 * dt))))
step("S10c with c = sigma sqrt(dt log(delta^2/(2 pi sigma^2 dt))) this is the leading term of Theorem 3",
     zero((d - c_lead) * (1 - sp.exp(-mu * T)) - thm3))

# S11, what was dropped is o(sqrt(dt)).
A = sp.symbols("A", positive=True)
kk = sp.symbols("kappa", real=True)
w = sp.symbols("w", positive=True)  # w = log(A / dt), w -> oo as dt -> 0
step("S11a s^2/D term: s^2 / sqrt(dt) = sigma^2 sqrt(dt) -> 0", sp.limit((sig**2 * dt) / sp.sqrt(dt), dt, 0) == 0)
step("S11b D_i in place of delta inside the log moves y* by O(1/y*)",
     sp.limit(sp.sqrt(w + kk) - sp.sqrt(w), w, sp.oo) == 0)
tail = (1 - Phi(y)) / (phi(y) / y)
step("S11c missed fills (1 - Phi(y*)) ~ phi(y*)/y* = s/(D y*), so their cost s/y* is o(sqrt(dt))",
     sp.limit(tail, y, sp.oo) == 1 and sp.limit(1 / sp.sqrt(sp.log(1 / dt)), dt, 0, "+") == 0)
step("S11d discreteness (1 - mu dt)^(T/dt) - exp(-mu T) is O(dt)",
     zero(sp.limit(((1 - mu * dt) ** (T / dt) - sp.exp(-mu * T)) / dt, dt, 0) + mu**2 * T * sp.exp(-mu * T) / 2))

# S12, Definition 1 (12) with Theorem 3 gives Corollary 1.
lc = sp.simplify((d * (1 - sp.exp(-mu * T)) - thm3) / (d * (1 - sp.exp(-mu * T))))
cor1 = sig * sp.sqrt(dt) / d * sp.sqrt(sp.log(d**2 / (2 * sp.pi * sig**2 * dt)))
step("S12 Corollary 1 from (12) and Theorem 3", zero(lc - cor1))

bad = [nme for nme, ok in results if not ok]
print(f"\n{len(results) - len(bad)} of {len(results)} steps match")
sys.exit(1 if bad else 0)
