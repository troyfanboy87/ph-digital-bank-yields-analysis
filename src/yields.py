"""
yields.py — core math for the after-tax yield analysis.

Every function here is small on purpose: each one answers exactly one
question, so you can test them individually and explain them in an
interview.

Key concept: the 20% final withholding tax (retained under CMEPA, 2025)
is deducted from INTEREST EARNED, not from your balance. So a bank
advertising 4.0% effectively pays you 4.0% * 0.80 = 3.2%.
"""

WITHHOLDING_TAX = 0.20  # 20% final withholding tax on deposit interest


def after_tax_rate(advertised_rate_pct: float) -> float:
    """Convert an advertised annual rate (%) to the effective
    after-tax annual rate (%).

    >>> after_tax_rate(4.0)
    3.2
    """
    return advertised_rate_pct * (1 - WITHHOLDING_TAX)


def grow_lump_sum(principal: float, annual_rate_pct: float,
                  days: int = 365, compounds_per_year: int = 365) -> float:
    """Grow a one-time deposit with compound interest.

    Digital banks that credit interest daily are modeled with
    compounds_per_year=365; monthly crediting uses 12.

    Returns the final balance (principal + interest).

    >>> grow_lump_sum(1000, 0)          # 0% interest -> nothing changes
    1000.0
    >>> grow_lump_sum(1000, 100, 365, 1)  # 100%/yr, compounded once
    2000.0
    """
    r = annual_rate_pct / 100
    periods = compounds_per_year * (days / 365)
    return principal * (1 + r / compounds_per_year) ** periods


def grow_with_monthly_deposits(monthly_deposit: float, annual_rate_pct: float,
                               months: int = 12,
                               compounds_per_year: int = 365) -> float:
    """Simulate depositing a fixed amount at the START of each month,
    with interest compounding between deposits.

    This models a realistic saving habit (e.g., setting aside part of
    an allowance or salary every month) rather than a lump sum.

    Returns the final balance after `months` months.
    """
    r = annual_rate_pct / 100
    balance = 0.0
    days_per_month = 365 / 12
    for _ in range(months):
        balance += monthly_deposit
        # compound the whole balance for one month
        periods = compounds_per_year * (days_per_month / 365)
        balance *= (1 + r / compounds_per_year) ** periods
    return balance


def monthly_balances(monthly_deposit: float, annual_rate_pct: float,
                     months: int = 12,
                     compounds_per_year: int = 365) -> list:
    """Same as grow_with_monthly_deposits, but returns the balance at
    the end of EVERY month — useful for plotting growth over time."""
    r = annual_rate_pct / 100
    balance = 0.0
    days_per_month = 365 / 12
    history = []
    for _ in range(months):
        balance += monthly_deposit
        periods = compounds_per_year * (days_per_month / 365)
        balance *= (1 + r / compounds_per_year) ** periods
        history.append(balance)
    return history
