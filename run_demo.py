"""Runs every step and writes the results to results/results.md and results/convergence.png."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))
from lookback import (call_price, delta_central, implied_vol_brent, implied_vol_newton,
                      price_european_call, price_lookback, price_lookback_antithetic,
                      price_lookback_control)

S0, R, T, SIGMA, N = 100.0, 0.02, 1.0, 0.20, 10_000
out = Path("results"); out.mkdir(exist_ok=True)
lines = ["# Results", "", f"Parameters: S0 = {S0}, r = {R:.0%}, T = {T} year, sigma = {SIGMA:.0%}, "
         f"252 daily steps, {N:,} paths, seed 0.", ""]

# 1. Implied volatility: recover sigma from Black-Scholes prices (round-trip check)
lines += ["## 1. Implied volatility (round-trip check)", "",
          "| Strike | Price at sigma = 20% | Newton | Brent |", "|---|---|---|---|"]
for K in range(80, 121, 10):
    p = call_price(S0, K, R, SIGMA, T)
    lines.append(f"| {K} | {p:.4f} | {implied_vol_newton(p, S0, K, R, T):.6f} | "
                 f"{implied_vol_brent(p, S0, K, R, T):.6f} |")

# 2. Control: Monte Carlo European call vs Black-Scholes
bs = call_price(S0, 100, R, SIGMA, T)
mc = price_european_call(S0, 100, R, SIGMA, T, n_paths=N)
lo, hi = mc.ci95
lines += ["", "## 2. Sanity check: European call (K = 100)", "",
          f"Black-Scholes: {bs:.4f}. Monte Carlo: {mc.price:.4f}, 95% CI [{lo:.4f}, {hi:.4f}]. "
          f"Black-Scholes inside the interval: {'yes' if lo <= bs <= hi else 'no'}."]

# 3. Lookback price and variance reduction
plain = price_lookback(S0, R, SIGMA, T, n_paths=N)
anti = price_lookback_antithetic(S0, R, SIGMA, T, n_paths=N)
ctrl = price_lookback_control(S0, R, SIGMA, T, n_paths=N)
lines += ["", "## 3. Lookback put price, payoff max(S) - S_T", "",
          "| Method | Price | Std error | 95% CI | Error reduction |", "|---|---|---|---|---|"]
for name, res in [("Plain Monte Carlo", plain), ("Antithetic variates", anti), ("Control variate (call)", ctrl)]:
    a, b = res.ci95
    lines.append(f"| {name} | {res.price:.4f} | {res.std_error:.4f} | [{a:.3f}, {b:.3f}] | "
                 f"x{plain.std_error / res.std_error:.2f} |")

# 4. Delta: same draws vs different draws, repeated over 20 seeds
same = np.array([delta_central(S0, R, SIGMA, T, same_seed=True, seed=s, n_paths=N) for s in range(20)])
diff = np.array([delta_central(S0, R, SIGMA, T, same_seed=False, seed=2 * s, n_paths=N) for s in range(20)])
lines += ["", "## 4. Delta by central difference, (P(101) - P(99)) / 2, over 20 seeds", "",
          "| Draws | Mean delta | Std across seeds |", "|---|---|---|",
          f"| Same draws for both prices | {same.mean():.4f} | {same.std(ddof=1):.4f} |",
          f"| Different draws | {diff.mean():.4f} | {diff.std(ddof=1):.4f} |"]

# 5. Convergence plot
ns = [500, 1000, 2000, 5000, 10000, 20000]
errs = {name: [f(S0, R, SIGMA, T, n_paths=n).std_error for n in ns]
        for name, f in [("Plain", price_lookback), ("Antithetic", price_lookback_antithetic),
                        ("Control variate", price_lookback_control)]}
fig, ax = plt.subplots(figsize=(6, 4))
for name, e in errs.items():
    ax.loglog(ns, e, marker="o", label=name)
ax.set_xlabel("Number of paths"); ax.set_ylabel("Standard error of the price")
ax.set_title("Monte Carlo error vs number of paths"); ax.legend(); ax.grid(True, which="both", alpha=0.3)
fig.tight_layout(); fig.savefig(out / "convergence.png", dpi=120)

(out / "results.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
