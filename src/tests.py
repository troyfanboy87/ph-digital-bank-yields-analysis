"""
tests.py — sanity checks for yields.py.

No test framework needed, just plain asserts. Run with:
    PYTHONPATH=src python src/tests.py
"""

import math

from yields import (after_tax_rate, grow_lump_sum,
                    grow_with_monthly_deposits, monthly_balances)


def close(a, b, tol=1e-6):
    """True if two floats are basically equal."""
    return math.isclose(a, b, rel_tol=tol, abs_tol=tol)


# --- after_tax_rate: you keep exactly 80% of the advertised rate ---
assert close(after_tax_rate(4.0), 3.2)
assert close(after_tax_rate(0.0), 0.0)
assert close(after_tax_rate(15.0), 12.0)

# --- grow_lump_sum: edge cases with obvious answers ---
# 0% interest -> balance never changes
assert close(grow_lump_sum(1000, 0), 1000)
# 100%/yr compounded once -> money exactly doubles
assert close(grow_lump_sum(1000, 100, days=365, compounds_per_year=1), 2000)
# more frequent compounding should never earn LESS
daily = grow_lump_sum(10000, 4.0, compounds_per_year=365)
monthly = grow_lump_sum(10000, 4.0, compounds_per_year=12)
assert daily >= monthly

# --- grow_with_monthly_deposits ---
# 0% interest -> final balance is just the sum of deposits
assert close(grow_with_monthly_deposits(3000, 0, months=12), 36000)
# with positive interest you must end up with more than you put in
assert grow_with_monthly_deposits(3000, 3.2, months=12) > 36000

# --- monthly_balances must agree with grow_with_monthly_deposits ---
history = monthly_balances(3000, 3.2, months=12)
assert len(history) == 12
assert close(history[-1], grow_with_monthly_deposits(3000, 3.2, months=12))
# the balance should only ever go up (we deposit every month)
assert all(later > earlier for earlier, later in zip(history, history[1:]))

print("All tests passed ✅")
