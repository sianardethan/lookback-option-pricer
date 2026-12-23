"""Black-Scholes formulas for a European call (no dividends)."""
import numpy as np
from scipy.stats import norm


def d1_d2(S, K, r, sigma, T):
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    return d1, d1 - sigma * np.sqrt(T)


def call_price(S, K, r, sigma, T):
    """Price of a European call."""
    d1, d2 = d1_d2(S, K, r, sigma, T)
    return S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)


def call_vega(S, K, r, sigma, T):
    """Sensitivity of the call price to volatility (dPrice / dSigma)."""
    d1, _ = d1_d2(S, K, r, sigma, T)
    return S * norm.pdf(d1) * np.sqrt(T)
