# Lookback Option Pricer (Monte Carlo)

Pricing of an exotic option, the floating-strike lookback put, whose payoff is **max(S) − S_T**: the holder sells at the highest price reached during the year. No closed-form price exists for daily monitoring, so it is priced by Monte Carlo simulation.

> Personal reimplementation of a team project from the *Investment and Financial Products* course at ESIEA. In the original project I was responsible for implied volatility calibration and delta estimation.

## What it does

| Step | Method | File |
|---|---|---|
| Implied volatility | Newton's method on Black-Scholes, checked with Brent | `implied_vol.py` |
| Simulation | Geometric Brownian motion, 252 daily steps, risk-neutral drift | `monte_carlo.py` |
| Sanity check | Monte Carlo European call vs Black-Scholes formula | `monte_carlo.py` |
| Variance reduction | Antithetic variates and control variate (European call) | `monte_carlo.py` |
| Hedging | Delta by central difference, same vs different random draws | `monte_carlo.py` |

## Key results

S0 = 100, r = 2%, T = 1 year, σ = 20%, 10,000 paths ([full results](results/results.md)):

| Method | Price | 95% confidence interval | Error reduction |
|---|---|---|---|
| Plain Monte Carlo | 14.98 | [14.78, 15.19] | x1.00 |
| Antithetic variates | 15.04 | [14.92, 15.16] | x1.73 |
| Control variate | 14.97 | [14.79, 15.15] | x1.15 |

- **Delta ≈ 0.15.** With the same random draws for both prices, the estimate varies by 0.0009 across seeds. With different draws it varies by 0.077, about 80 times more: the simulation noise is larger than the price difference being measured.
- **The Monte Carlo European call (8.89) contains the Black-Scholes price (8.92)** in its confidence interval, which validates the simulation.

![Convergence](results/convergence.png)

## Run it

```bash
pip install -r requirements.txt
python run_demo.py      # writes results/results.md and results/convergence.png
pytest                  # 12 tests
```

## Takeaways

- Antithetic variates work well here because the payoff moves strongly with the direction of the path.
- The European call is only a moderate control variate: it depends on the final price, while the lookback also depends on the path's maximum.
- For finite-difference Greeks, reusing the same random numbers is essential.
