# Rederiving the closed form

Moallemi and Sağlam (2013), Operations Research 61(5). Page numbers are the journal's. Equation numbers like (10) are theirs. A tag like (S1) after an equation is my step number, and [algebra/check.py](algebra/check.py) checks the step with that tag in sympy. Every tagged step agrees with the paper unless the text says otherwise.

I did this by hand first and then wrote the sympy check. Where the paper proves something I only followed, I say so.

## The model (pp. 1073 to 1076)

The bid is $S_t = S_0 + \sigma B_t$ (equation 2). Impatient buyers arrive as a Poisson process with rate $\mu$, and each will pay up to $\delta$ above the bid (equation 4). One seller has one share and must be out by $T$.

In the latency model (Section 3, p. 1076) time is cut into $n$ slots of length $\Delta t$, $T = n\Delta t$, $T_i = i\Delta t$. A price $\ell_i$ chosen at $T_i$ only reaches the market at $T_{i+1}$ and stays there until $T_{i+2}$. When it lands one of three things happens.

1. The bid has crossed it, $S_{T_{i+1}} \ge \ell_i$, and the share sells at $S_{T_{i+1}}$.
2. Otherwise a buyer arrives in $(T_{i+1}, T_{i+2})$, with probability $\mu\Delta t$, and $\ell_i \le S_{T_{i+1}} + \delta$. The share sells at $\ell_i$.
3. Otherwise the order rests and the next price takes over.

The last price is a market order, $\ell_{n-1} = -\infty$. The value is $h_0(\Delta t) = \max \mathsf{E}[P] - S_0$ (equation 8), and $h_i$ is the same thing seen from $T_i$, relative to $S_{T_i}$, given no fill yet (equation 9).

## One slot of the Bellman equation, equation (10) (p. 1077)

Write $\ell_i = S_{T_i} + u$ and let $X = S_{T_{i+1}} - S_{T_i} \sim N(0, s^2)$ with $s = \sigma\sqrt{\Delta t}$. Buyers are independent of prices, so not having been filled before $T_{i+1}$ tells me nothing about $X$. Relative to $S_{T_i}$ the payoff is

$$
X\thinspace \mathbf{1}\lbrace X \ge u\rbrace  \mkern5mu +\mkern5mu \mathbf{1}\lbrace X < u\rbrace \Big[\mu\Delta t\thinspace \mathbf{1}\lbrace X \ge u-\delta\rbrace \thinspace u \mkern5mu +\mkern5mu \big(1-\mu\Delta t\thinspace \mathbf{1}\lbrace X \ge u-\delta\rbrace \big)\big(h_{i+1} + X\big)\Big].
$$

With $a = u/s$ and $b = (u-\delta)/s$ the four Gaussian pieces are

$$
\mathsf{E}[X\mathbf{1}\lbrace X\ge u\rbrace ] = s\phi(a),\quad
\mathsf{E}[X\mathbf{1}\lbrace X< u\rbrace ] = -s\phi(a),\quad
\mathsf{E}[X\mathbf{1}\lbrace u-\delta\le X< u\rbrace ] = s\big(\phi(b)-\phi(a)\big),
$$

and $\mathsf{P}(u-\delta \le X < u) = \Phi(a) - \Phi(b)$. The two $s\phi(a)$ terms cancel and what is left is

$$
h_i = \max_u \Big\lbrace \mu\Delta t\Big[u\big(\Phi(a)-\Phi(b)\big) + s\big(\phi(a)-\phi(b)\big)\Big] + h_{i+1}\Big[(1-\mu\Delta t)\Phi(a) + \mu\Delta t\thinspace \Phi(b)\Big]\Big\rbrace \quad \ldots\ldots\ldots \quad \text{(S1)}
$$

which is their (10). At $T_{n-1}$ the order is a market order that sells at $S_{T_n}$, worth nothing relative to $S_{T_{n-1}}$, so

$$
h_{n-1} = 0 \quad \ldots\ldots\ldots \quad \text{(S2)}
$$

their (11).

That the best $u$ doesn't depend on the price, so the policy is a peg, comes from the same independence. I followed the argument in their Appendix A (Lemma 3) and didn't redo it line by line.

## The benchmarks without latency

Lemma 1 (p. 1075). With no latency the seller pegs at $S_t + \delta$ and fills at the first buyer. The bid is a martingale, so only the premium counts,

$$
\bar h_0 = \int_0^T \delta\thinspace \mu e^{-\mu t}\thinspace dt = \delta\big(1-e^{-\mu T}\big) \quad \ldots\ldots\ldots \quad \text{(S3)}
$$

their (6).

Lemma 2 (p. 1079), discrete time with no latency. Pegging at $S_{T_i}+\delta$ gives $h_i = \mu\Delta t\thinspace \delta + (1-\mu\Delta t)h_{i+1}$ over $n$ slots, so

$$
h^{\mathsf D}_0 = \delta\big(1-(1-\mu\Delta t)^n\big) \quad \ldots\ldots\ldots \quad \text{(S4)}
$$

Since $\log(1-x) \le -x$,

$$
(1-\mu\Delta t)^{T/\Delta t} \le e^{-\mu T} \quad \ldots\ldots\ldots \quad \text{(S5)}
$$

the upper side of the bound after Lemma 2.

The lower side is the one place my rederivation differs from the paper. The paper states that for $0<\Delta t<1/\mu$

$$
e^{-\mu T-\frac12\mu^2T\Delta t} \le (1-\mu\Delta t)^{T/\Delta t}.
$$

Taking logs and writing $x=\mu\Delta t$, this needs $\log(1-x) \ge -x-\tfrac12x^2$. I get the opposite. The function $f(x)=\log(1-x)+x+\tfrac12x^2$ is zero at $x=0$ and has $f'(x)=-x^2/(1-x)<0$, so $f(x)<0$ for every $x$ in $(0,1)$ and

$$
(1-\mu\Delta t)^{T/\Delta t} < e^{-\mu T-\frac12\mu^2T\Delta t} \quad \ldots\ldots\ldots \quad \text{(S5b)}
$$

This is where I differ. The terms the expansion leaves out, $-x^3/3-x^4/4-\dots$, all have the same sign, so the gap is third order and very small at short delays. With the Goldman Sachs parameters it shows at 500 ms, where the stated lower side is 0.121785<!--nc--> and the value is 0.120903<!--nc-->. At 5 ms the two agree to six decimals. The bound on $|h^{\mathsf D}_0-\bar h_0|$ that follows from it is exceeded at 500 ms too, 0.01376<!--nc--> $\delta$ against 0.01353<!--nc--> $\delta$.

The conclusion of Section 4.3 doesn't depend on the constant. Using $\log(1-x)\ge -x/(1-x)$ instead gives

$$
e^{-\mu T/(1-\mu\Delta t)} \le (1-\mu\Delta t)^{T/\Delta t}, \qquad \big|h^{\mathsf D}_0-\bar h_0\big| \le \frac{\delta\mu^2Te^{-\mu T}\Delta t}{1-\mu\Delta t} \quad \ldots\ldots\ldots \quad \text{(S5c)}
$$

which is still $O(\Delta t)$. So the grid on its own still costs far less than latency, as the paper says. The same line is printed in the working paper and on p. 1079 of the published article. I've read it several times and checked it at 50 digit precision over a range of $\mu$, $T$ and $\Delta t$, and I'd welcome being shown what I've missed.

So with $\mu\Delta t$ as the chance of a buyer per slot, the discrete model without latency is worth slightly more than the continuous one, by $O(\Delta t)$. That is the side point in Almgren's comment.

## Small $\Delta t$ (Theorem 2 on p. 1077, Section 4.2 on p. 1078)

This is where the closed form comes from. Theorem 2 says the best price sits about $\sigma\sqrt{\Delta t \log(1/\Delta t)}$ under $S + \delta$, so write $u = \delta - s y$ with $y$ the shading in units of $s$. As $\Delta t \to 0$, $a = u/s \to \infty$, so $\Phi(a) \to 1$ and $\phi(a) \to 0$ faster than any power of $\Delta t$. Using $\Phi(-y) = 1-\Phi(y)$, (10) becomes

$$
h_i = h_{i+1} + \mu\Delta t\thinspace g(y), \qquad g(y) = (D - s y)\Phi(y) - s\phi(y), \qquad D = \delta - h_{i+1} \quad \ldots\ldots\ldots \quad \text{(S6)}
$$

$D$ is what a fill is worth over waiting. Then

$$
g'(y) = D\phi(y) - s\Phi(y) \quad \ldots\ldots\ldots \quad \text{(S7)}
$$

so at the best $y^{\ast}$, $\phi(y^{\ast})/\Phi(y^{\ast}) = s/D$, and

$$
g(y^{\ast}) = \Phi(y^{\ast})\Big(D - s y^{\ast} - \frac{s^2}{D}\Big) \quad \ldots\ldots\ldots \quad \text{(S8)}
$$

With $\Phi(y^{\ast}) \to 1$ the condition is $\phi(y^{\ast}) = s/D$, that is

$$
y^{\ast 2} = \log\frac{D^2}{2\pi\sigma^2\Delta t} \quad \ldots\ldots\ldots \quad \text{(S9)}
$$

At $D = \delta$ this is $\log(L/\Delta t)$ with $L = \delta^2/(2\pi\sigma^2)$, and at the smallest $D$ allowed by Lemma 4, $D = \delta(1-\mu\Delta t)^n$, it is

$$
y^{\ast 2} = \log\frac{R(\Delta t)}{\Delta t} \quad \ldots\ldots\ldots \quad \text{(S9b)}
$$

Those are the two ends of the interval in Theorem 2, which uses $\alpha L$ with $\alpha > 1$ at the first end to leave room for what I drop below. This is a heuristic version of Theorem 2. The existence, uniqueness and the bounds for finite $\Delta t$ are in their Appendix B, which I followed but didn't redo.

Now hold the shading fixed at $c = s y^{\ast}$ with $D = \delta$. The recursion $h_i = (1-\mu\Delta t)h_{i+1} + \mu\Delta t(\delta - c)$ with $h_{n-1} = 0$ solves to

$$
h_0 = (\delta - c)\big(1-(1-\mu\Delta t)^{n-1}\big) \quad \ldots\ldots\ldots \quad \text{(S10a)}
$$

As $\Delta t \to 0$

$$
(1-\mu\Delta t)^{T/\Delta t - 1} \to e^{-\mu T} \quad \ldots\ldots\ldots \quad \text{(S10b)}
$$

and with $c = \sigma\sqrt{\Delta t \log(\delta^2/(2\pi\sigma^2\Delta t))}$

$$
h_0 \to (\delta - c)\big(1-e^{-\mu T}\big) = \bar h_0\Big(1 - \frac{\sigma}{\delta}\sqrt{\Delta t \log\frac{\delta^2}{2\pi\sigma^2\Delta t}}\Big) \quad \ldots\ldots\ldots \quad \text{(S10c)}
$$

the leading term of Theorem 3 (p. 1078).

What got dropped, and why each piece is $o(\sqrt{\Delta t})$.

- The $s^2/D$ term is $O(\Delta t)$ $\ldots\ldots\ldots$ (S11a)
- Using $\delta$ for $D_i$ inside the log moves $y^{\ast}$ by $O(1/y^{\ast})$, so the price by $O(s/y^{\ast})$ $\ldots\ldots\ldots$ (S11b)
- Buyers missed because the bid fell more than $s y^{\ast}$ cost about $D\thinspace (1-\Phi(y^{\ast})) \approx D\thinspace \phi(y^{\ast})/y^{\ast} = s/y^{\ast}$ per buyer $\ldots\ldots\ldots$ (S11c)
- Discrete slots, $(1-\mu\Delta t)^{T/\Delta t}$ against $e^{-\mu T}$, is $O(\Delta t)$ $\ldots\ldots\ldots$ (S11d)

The biggest of these is $s/y^{\ast}$, of order $\sqrt{\Delta t/\log(1/\Delta t)}$. That matches the error rate their Appendix C proves, and it is only smaller than the main term by a factor of $\log(1/\Delta t)$. So at realistic latencies I'd expect the exact cost to sit visibly off the closed form, and how far is a number the simulation should show. I followed the Appendix C proof but didn't redo it.

## Corollary 1 (p. 1078)

Definition 1, equation (12), is $\mathrm{LC}(\Delta t) = (\bar h_0 - h_0(\Delta t))/\bar h_0$. Putting Theorem 3 in gives

$$
\mathrm{LC}(\Delta t) = \frac{\sigma\sqrt{\Delta t}}{\delta}\sqrt{\log\frac{\delta^2}{2\pi\sigma^2\Delta t}} + o(\sqrt{\Delta t}) \quad \ldots\ldots\ldots \quad \text{(S12)}
$$

It is the same expression as equation (1) on p. 1072.

## What this leaves open

The algebra checks out at every step I redid except the lower side of the bound after Lemma 2, where the constant needs adjusting and the conclusion stands. What it can't say is how big the $o(\sqrt{\Delta t})$ part is at a given $\Delta t$. That is what the exact dynamic program and the simulation are for.
