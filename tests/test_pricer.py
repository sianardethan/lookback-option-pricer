import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from lookback import (call_price, implied_vol_newton, price_european_call, price_lookback,
                      price_lookback_antithetic)

S0, R, T = 100.0, 0.02, 1.0


@pytest.mark.parametrize("K", [80, 100, 120])
@pytest.mark.parametrize("sigma", [0.1, 0.2, 0.4])
def test_implied_vol_recovers_sigma(K, sigma):
    price = call_price(S0, K, R, sigma, T)
    assert implied_vol_newton(price, S0, K, R, T) == pytest.approx(sigma, abs=1e-6)


def test_mc_call_matches_black_scholes():
    res = price_european_call(S0, 100, R, 0.2, T, n_paths=20_000)
    lo, hi = res.ci95
    assert lo <= call_price(S0, 100, R, 0.2, T) <= hi


def test_lookback_is_worth_more_than_atm_call():
    # max(S) - S_T is never negative and is usually large, so it should cost more than the call
    assert price_lookback(S0, R, 0.2, T).price > call_price(S0, 100, R, 0.2, T)


def test_antithetic_reduces_error():
    assert price_lookback_antithetic(S0, R, 0.2, T).std_error < price_lookback(S0, R, 0.2, T).std_error
