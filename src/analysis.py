"""
analysis.py — loads data/rates.csv, compares banks, and saves charts
to outputs/.

Run from the project root:
    PYTHONPATH=src python src/analysis.py          # default: PHP 3,000/month
    PYTHONPATH=src python src/analysis.py 5000     # or your own amount
"""

import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from yields import after_tax_rate, grow_with_monthly_deposits, monthly_balances

# Anchor all paths to the project root (the folder above src/), so the
# script works no matter which directory you run it from.
ROOT = Path(__file__).resolve().parent.parent
OUTPUTS = ROOT / "outputs"
OUTPUTS.mkdir(exist_ok=True)  # create outputs/ on a fresh clone

# ---------- 1. Load and prepare the data ----------
rates = pd.read_csv(ROOT / "data" / "rates.csv")

# This analysis compares BASE rates only. Conditional promo rates
# (like Maya's mission-boosted 15%) have caps and requirements that
# make them a different product — noted in the README instead.
base = rates[rates["rate_type"] == "base"].copy()

base["after_tax_rate_pct"] = base["advertised_rate_pct"].apply(after_tax_rate)
base["label"] = base["bank"] + "\n" + base["product"]

# crediting frequency -> compounding periods per year
base["compounds_per_year"] = base["crediting"].map({"daily": 365, "monthly": 12})

print("=== Advertised vs after-tax base rates ===")
print(base[["bank", "product", "advertised_rate_pct", "after_tax_rate_pct"]]
      .sort_values("after_tax_rate_pct", ascending=False)
      .to_string(index=False))

# ---------- 2. Chart 1: advertised vs after-tax ----------
plot_df = base.sort_values("advertised_rate_pct", ascending=True)

fig, ax = plt.subplots(figsize=(10, 6))
y = range(len(plot_df))
ax.barh(y, plot_df["advertised_rate_pct"], height=0.6,
        color="#c9d6ea", label="Advertised rate")
ax.barh(y, plot_df["after_tax_rate_pct"], height=0.6,
        color="#1a2980", label="After 20% withholding tax")
ax.set_yticks(list(y))
ax.set_yticklabels(plot_df["label"], fontsize=9)
ax.set_xlabel("Annual interest rate (%)")
ax.set_title("PH digital banks: what they advertise vs what you keep\n"
             "(base rates, as of Aug 2026 — verify in app)")
ax.legend(loc="lower right")
ax.grid(axis="x", alpha=0.3)
for i, (adv, net) in enumerate(zip(plot_df["advertised_rate_pct"],
                                   plot_df["after_tax_rate_pct"])):
    ax.text(net - 0.05, i, f"{net:.2f}%", va="center", ha="right",
            color="white", fontsize=8, fontweight="bold")
fig.tight_layout()
fig.savefig(OUTPUTS / "advertised_vs_after_tax.png", dpi=150)
print("\nSaved outputs/advertised_vs_after_tax.png")

# ---------- 3. Scenario: saving a fixed amount monthly for 1 year ----------
# Default is PHP 3,000/month, or pass your own: python src/analysis.py 5000
MONTHLY = float(sys.argv[1]) if len(sys.argv) > 1 else 3000
MONTHS = 12

base["final_balance"] = base.apply(
    lambda row: grow_with_monthly_deposits(
        MONTHLY, row["after_tax_rate_pct"], MONTHS, row["compounds_per_year"]),
    axis=1,
)
base["total_deposited"] = MONTHLY * MONTHS
base["interest_earned"] = base["final_balance"] - base["total_deposited"]

summary = (base[["bank", "product", "advertised_rate_pct",
                 "after_tax_rate_pct", "interest_earned", "final_balance"]]
           .sort_values("interest_earned", ascending=False)
           .round(2))

print(f"\n=== Depositing PHP {MONTHLY:,.0f}/month for {MONTHS} months ===")
print(summary[["bank", "product", "after_tax_rate_pct", "interest_earned"]]
      .to_string(index=False))

# also save the full table so results can be inspected without rerunning
summary.to_csv(OUTPUTS / "summary.csv", index=False)
print("\nSaved outputs/summary.csv")

# ---------- 4. Chart 2: growth over time, top banks ----------
top = base.sort_values("after_tax_rate_pct", ascending=False).head(5)

fig, ax = plt.subplots(figsize=(10, 6))
for _, row in top.iterrows():
    history = monthly_balances(MONTHLY, row["after_tax_rate_pct"],
                               MONTHS, row["compounds_per_year"])
    # interest earned = balance minus what you deposited yourself
    interest_history = [bal - MONTHLY * (m + 1)
                        for m, bal in enumerate(history)]
    ax.plot(range(1, MONTHS + 1), interest_history, marker="o", markersize=3,
            label=f'{row["bank"]} {row["product"]} '
                  f'(₱{interest_history[-1]:,.0f} after 1 yr)')
ax.set_xlabel("Month")
ax.set_ylabel("Cumulative interest earned (PHP, after tax)")
ax.set_title(f"Saving ₱{MONTHLY:,.0f}/month for a year — "
             f"interest earned by bank (after 20% tax)")
ax.legend(fontsize=8)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(OUTPUTS / "monthly_saving_growth.png", dpi=150)
print("Saved outputs/monthly_saving_growth.png")
