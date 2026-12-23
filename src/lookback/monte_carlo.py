"""Monte Carlo pricing of a floating-strike lookback put: payoff = max(S_t) - S_T.

The stock follows a geometric Brownian motion under the risk-neutral measure,
observed once per trading day (discrete monitoring), S0 included in the maximum.
"""
from dataclasses import dataclass

import numpy as np

from .black_scholes import call_price


@dataclass
class MCResult:
    price: float
    std_error: float

    @property
    def ci95(self):
        half = 1.96 * self.std_error
        return self.price - half, self.price + half


def simulate_paths(S0, r, sigma, T, n_steps, z):
    """Turn standard normal draws z (n_paths x n_steps) into price paths, S0 included."""
    dt = T / n_steps
    log_steps = (r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z
    log_paths = np.cumsum(log_steps, axis=1)
    paths = S0 * np.exp(log_paths)
    return np.hstack([np.full((z.shape[0], 1), S0), paths])


def lookback_payoff(paths):
    return paths.max(axis=1) - paths[:, -1]


def _result(discounted):
    return MCResult(discounted.mean(), discounted.std(ddof=1) / np.sqrt(len(discounted)))


def price_lookback(S0, r, sigma, T, n_steps=252, n_paths=10_000, seed=0):
    """Plain Monte Carlo."""
    z = np.random.default_rng(seed).standard_normal((n_paths, n_steps))
    payoff = lookback_payoff(simulate_paths(S0, r, sigma, T, n_steps, z))
    return _result(np.exp(-r * T) * payoff)


def price_lookback_antithetic(S0, r, sigma, T, n_steps=252, n_paths=10_000, seed=0):
    """Antithetic variates: each draw z is paired with -z, and the two payoffs are averaged.

    Uses n_paths / 2 independent draws, so the total number of paths is the same as plain MC.
    """
    z = np.random.default_rng(seed).standard_normal((n_paths // 2, n_steps))
    p_plus = lookback_payoff(simulate_paths(S0, r, sigma, T, n_steps, z))
    p_minus = lookback_payoff(simulate_paths(S0, r, sigma, T, n_steps, -z))
    return _result(np.exp(-r * T) * 0.5 * (p_plus + p_minus))


def price_lookback_control(S0, r, sigma, T, K=100, n_steps=252, n_paths=10_000, seed=0):
    """Control variate: the European call on the same paths, whose exact price is known (Black-Scholes)."""
    z = np.random.default_rng(seed).standard_normal((n_paths, n_steps))
    paths = simulate_paths(S0, r, sigma, T, n_steps, z)
    disc = np.exp(-r * T)
    y = disc * lookback_payoff(paths)
    x = disc * np.maximum(paths[:, -1] - K, 0.0)
    beta = np.cov(y, x)[0, 1] / x.var(ddof=1)
    adjusted = y - beta * (x - call_price(S0, K, r, sigma, T))
    return _result(adjusted)


def price_european_call(S0, K, r, sigma, T, n_steps=252, n_paths=10_000, seed=0):
    """Sanity check: Monte Carlo price of a European call, to compare with Black-Scholes."""
    z = np.random.default_rng(seed).standard_normal((n_paths, n_steps))
    paths = simulate_paths(S0, r, sigma, T, n_steps, z)
    return _result(np.exp(-r * T) * np.maximum(paths[:, -1] - K, 0.0))


def delta_central(S0, r, sigma, T, h=1.0, same_seed=True, seed=0, **kw):
    """Delta = (P(S0 + h) - P(S0 - h)) / (2h).

    same_seed=True uses the same random draws for both prices (common random numbers),
    so the noise cancels out in the difference.
    """
    seed_down = seed if same_seed else seed + 1
    up = price_lookback(S0 + h, r, sigma, T, seed=seed, **kw).price
    down = price_lookback(S0 - h, r, sigma, T, seed=seed_down, **kw).price
    return (up - down) / (2 * h)
