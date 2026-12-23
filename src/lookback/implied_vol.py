"""Implied volatility: the sigma that makes the Black-Scholes price equal the market price."""
from scipy.optimize import brentq

from .black_scholes import call_price, call_vega


def implied_vol_newton(price, S, K, r, T, sigma0=0.2, tol=1e-6, max_iter=100):
    """Newton's method: sigma_new = sigma - (BS(sigma) - price) / vega(sigma).

    Stops when two successive values differ by less than `tol`.
    Raises ValueError if it does not converge (e.g. vega close to zero).
    """
    sigma = sigma0
    for _ in range(max_iter):
        vega = call_vega(S, K, r, sigma, T)
        if vega < 1e-10:
            raise ValueError("Vega too small: Newton cannot continue")
        new_sigma = sigma - (call_price(S, K, r, sigma, T) - price) / vega
        if new_sigma <= 0:
            raise ValueError("Newton step gave a negative volatility")
        if abs(new_sigma - sigma) < tol:
            return new_sigma
        sigma = new_sigma
    raise ValueError("Newton did not converge")


def implied_vol_brent(price, S, K, r, T, low=1e-4, high=5.0):
    """Bracketing method (always converges if the price is valid). Used as a check and as a fallback."""
    return brentq(lambda s: call_price(S, K, r, s, T) - price, low, high)


def implied_vol(price, S, K, r, T):
    """Newton first, Brent if Newton fails."""
    try:
        return implied_vol_newton(price, S, K, r, T)
    except ValueError:
        return implied_vol_brent(price, S, K, r, T)
