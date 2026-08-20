# 💰 Philippine Digital Bank After-Tax Yield Analysis

> How much do PH digital banks *actually* pay after the 20% final withholding tax on deposit interest?

Digital banks advertise headline rates (3%–4.5% base, up to 15% on conditional promos), but every peso of deposit interest in the Philippines is subject to a **20% final withholding tax** (retained under CMEPA, 2025). This project computes what savers actually keep, and compares banks under a realistic monthly-saving habit instead of a lump sum.

## Key findings (as of Aug 2026 rates — see limitations)

1. **The tax gap is invisible but consistent:** a bank advertising 4.00% effectively pays 3.20%. Across all banks surveyed, savers keep exactly 80% of the advertised rate.
2. **Rankings hold, but margins are thin:** at ₱3,000/month saved for a year (₱36,000 total deposited), the spread between the best base-rate account (Tonik Group Stash, ~₱711 interest) and a mid-tier one (MariBank, ~₱512) is about **₱199/year** — real, but small enough that app usability and promo conditions can reasonably outweigh it.
3. **Crediting frequency barely matters at these balances:** daily vs monthly compounding changes outcomes by only a few pesos per year at ₱36k — the advertised rate dominates.

![Advertised vs after-tax rates](outputs/advertised_vs_after_tax.png)

![Interest earned by bank](outputs/monthly_saving_growth.png)

## Method

- **Data** (`data/rates.csv`): base rates of 8 PH digital bank savings products, manually collected and dated. Conditional promo rates (e.g. Maya's mission-boosted rate, capped at ₱100k) are recorded but excluded from the base comparison, since they're effectively a different product.
- **After-tax rate** = advertised rate × (1 − 0.20).
- **Growth model** (`src/yields.py`): compound interest with crediting frequency mapped to compounding periods (daily = 365/yr, monthly = 12/yr). The monthly-saving scenario deposits a fixed amount at the start of each month and compounds the running balance.
- **Analysis** (`src/analysis.py`): builds the comparison table and both charts.

## Reproduce it

```bash
pip install -r requirements.txt
PYTHONPATH=src python src/analysis.py        # default: ₱3,000/month
PYTHONPATH=src python src/analysis.py 5000   # or model your own saving habit
```

Charts and a `summary.csv` of the full results table are written to `outputs/` (the folder is created automatically).

### Sanity checks

The math in `yields.py` is verified two ways:

```bash
PYTHONPATH=src python src/tests.py       # plain-assert tests (edge cases + consistency)
python -m doctest src/yields.py          # the examples in the docstrings
```

The tests check things with obvious answers — 0% interest changes nothing, 100%/yr compounded once exactly doubles money, deposits at 0% just sum up — plus consistency (e.g. `monthly_balances` must end at the same number `grow_with_monthly_deposits` returns, and daily compounding can never earn less than monthly).

## Limitations (read this)

- **Rates are a snapshot.** Digital bank rates changed multiple times in 2026 alone. Every row in `rates.csv` has a `verified_as_of` date; numbers should be re-verified in each bank's app before drawing conclusions.
- **Base rates only.** Conditional/promotional rates involve caps, spending missions, and lock-ins that need a separate model (planned — see below).
- **Simplified compounding.** Real banks compute daily interest on end-of-day balances; this model approximates deposits as start-of-month events.
- **Not financial advice.** This is a data analysis exercise about my own saving decisions.

## Roadmap

- [ ] Historical rate tracking (log rates monthly, analyze rate-cut trends)
- [ ] Model conditional promo rates with balance caps (e.g. Maya's boosted tier)
- [ ] Time deposits vs savings comparison
- [ ] Rebuild the pipeline queries in SQL as I learn it

---

*Built with Python, pandas, and Matplotlib.*
