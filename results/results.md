# Results

Parameters: S0 = 100.0, r = 2%, T = 1.0 year, sigma = 20%, 252 daily steps, 10,000 paths, seed 0.

## 1. Implied volatility (round-trip check)

| Strike | Price at sigma = 20% | Newton | Brent |
|---|---|---|---|
| 80 | 22.5429 | 0.200000 | 0.200000 |
| 90 | 14.8065 | 0.200000 | 0.200000 |
| 100 | 8.9160 | 0.200000 | 0.200000 |
| 110 | 4.9439 | 0.200000 | 0.200000 |
| 120 | 2.5469 | 0.200000 | 0.200000 |

## 2. Sanity check: European call (K = 100)

Black-Scholes: 8.9160. Monte Carlo: 8.8881, 95% CI [8.6179, 9.1582]. Black-Scholes inside the interval: yes.

## 3. Lookback put price, payoff max(S) - S_T

| Method | Price | Std error | 95% CI | Error reduction |
|---|---|---|---|---|
| Plain Monte Carlo | 14.9826 | 0.1042 | [14.779, 15.187] | x1.00 |
| Antithetic variates | 15.0393 | 0.0603 | [14.921, 15.158] | x1.73 |
| Control variate (call) | 14.9723 | 0.0907 | [14.794, 15.150] | x1.15 |

## 4. Delta by central difference, (P(101) - P(99)) / 2, over 20 seeds

| Draws | Mean delta | Std across seeds |
|---|---|---|
| Same draws for both prices | 0.1500 | 0.0009 |
| Different draws | 0.1603 | 0.0769 |
