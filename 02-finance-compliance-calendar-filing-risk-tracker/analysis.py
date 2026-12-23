"""
Finance Compliance Calendar and Filing Risk Tracker
SIMULATED DATA ONLY. Fixed seed. No real company data.
Builds a 12-month compliance calendar for a fictional Indian SaaS company,
scores filing risk, and quantifies penalty and cash exposure by deadline cluster.
Note: filing names and typical due-date patterns are illustrative for the
simulation. They are not legal or tax advice and must be checked against
current law before any real use.
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 7
OUT = Path(__file__).resolve().parent
rng = np.random.default_rng(SEED)

# Illustrative recurring obligations: name, category, due day, frequency,
# prep days needed, owner team, base late probability, penalty per day (INR),
# fixed penalty (INR), typical cash outflow linked to filing (INR)
OBLIGATIONS = [
    ("GST GSTR-1", "Indirect tax", 11, "monthly", 3, "Finance", 0.06, 50, 0, 0),
    ("GST GSTR-3B and tax payment", "Indirect tax", 20, "monthly", 5, "Finance", 0.08, 50, 0, 1850000),
    ("TDS payment (challan)", "Direct tax", 7, "monthly", 3, "Finance", 0.05, 0, 0, 640000),
    ("PF contribution (ECR)", "Payroll", 15, "monthly", 2, "HR and Finance", 0.04, 0, 0, 420000),
    ("ESI contribution", "Payroll", 15, "monthly", 2, "HR and Finance", 0.04, 0, 0, 85000),
    ("Professional tax", "Payroll", 10, "monthly", 1, "HR and Finance", 0.03, 0, 0, 28000),
    ("TDS return (24Q/26Q)", "Direct tax", 31, "quarterly", 7, "Finance", 0.12, 200, 0, 0),
    ("Advance tax instalment", "Direct tax", 15, "quarterly", 6, "Finance", 0.07, 0, 0, 2400000),
    ("Board meeting and minutes", "Corporate", 15, "quarterly", 5, "Company Secretary", 0.05, 0, 0, 0),
    ("ROC annual return (MGT-7)", "Corporate", 29, "annual", 14, "Company Secretary", 0.10, 100, 0, 0),
    ("ROC financial statements (AOC-4)", "Corporate", 30, "annual", 14, "Company Secretary", 0.10, 100, 0, 0),
    ("Income tax return", "Direct tax", 31, "annual", 20, "Finance", 0.09, 0, 5000, 0),
    ("Tax audit report", "Direct tax", 30, "annual", 18, "Finance", 0.11, 0, 0, 0),
    ("Statutory audit completion", "Audit", 30, "annual", 25, "Finance", 0.08, 0, 0, 0),
    ("FEMA and FDI reporting check", "Corporate", 15, "quarterly", 4, "Company Secretary", 0.09, 0, 0, 0),
    ("MSME vendor payment review", "Finance ops", 5, "monthly", 2, "Finance", 0.14, 0, 0, 950000),
]

# Calendar months for FY 2026-27 simulation: Apr 2026 to Mar 2027
months = pd.period_range("2026-04", "2027-03", freq="M")
# Annual items placed in a plausible simulated month (illustrative only)
annual_month = {
    "ROC annual return (MGT-7)": "2026-11",
    "ROC financial statements (AOC-4)": "2026-10",
    "Income tax return": "2026-10",
    "Tax audit report": "2026-09",
    "Statutory audit completion": "2026-09",
}
quarter_months = {"2026-06", "2026-09", "2026-12", "2027-03"}
# Illustrative month placement by obligation where the typical pattern differs
# from a plain quarter-end. Still illustrative, not a statement of current law.
obligation_months = {
    "TDS return (24Q/26Q)": {"2026-07", "2026-10", "2027-01"},
    "Advance tax instalment": {"2026-06", "2026-09", "2026-12", "2027-03"},
}

rows = []
for name, cat, due_day, freq, prep, owner, late_p, pen_day, pen_fixed, cash in OBLIGATIONS:
    for m in months:
        ms = str(m)
        if freq == "monthly":
            include = True
        elif freq == "quarterly":
            include = ms in obligation_months.get(name, quarter_months)
        else:
            include = annual_month.get(name) == ms
        if not include:
            continue
        # Month-end squeeze: deadlines in the first 15 days compete with close.
        close_pressure = 1.6 if due_day <= 15 else 1.0
        # September and October cluster pressure (audit plus tax season in simulation)
        cluster_pressure = 1.8 if ms in ("2026-09", "2026-10") else 1.0
        # Single-owner dependency: Company Secretary items have no backup in simulation
        owner_pressure = 1.4 if owner == "Company Secretary" else 1.0
        late_prob = min(late_p * close_pressure * cluster_pressure * owner_pressure, 0.85)
        expected_delay_days = late_prob * rng.uniform(4, 18)
        # Interest-like cost on late cash payment: 1.5% per month illustrative on cash due
        interest_cost = cash * 0.015 * (expected_delay_days / 30) if cash else 0
        penalty_cost = pen_day * expected_delay_days + pen_fixed * late_prob
        expected_cost = penalty_cost + interest_cost
        # Gross exposure if this filing is 15 days late: full penalty plus
        # illustrative interest on linked cash. This is the at-risk figure,
        # while expected_cost is probability weighted.
        exposure_15d = pen_day * 15 + pen_fixed + cash * 0.015 * 0.5
        # Risk score 0-100: probability, prep load, cash at stake, fixed penalty
        risk = (
            45 * late_prob
            + 25 * min(prep / 25, 1.0)
            + 20 * min(cash / 2400000, 1.0)
            + 10 * (1.0 if pen_fixed else min(pen_day / 200, 1.0))
        )
        rows.append({
            "obligation": name, "category": cat, "period": ms,
            "due_day": due_day, "frequency": freq, "prep_days_needed": prep,
            "owner": owner, "late_probability_pct": round(100 * late_prob, 1),
            "expected_delay_days": round(expected_delay_days, 2),
            "cash_linked_inr": cash,
            "expected_penalty_and_interest_inr": round(expected_cost, 2),
            "exposure_if_15_days_late_inr": round(exposure_15d, 2),
            "risk_score_0_100": round(risk, 1),
            "risk_band": "High" if risk >= 28 else ("Medium" if risk >= 20 else "Low"),
        })

cal = pd.DataFrame(rows).sort_values(["period", "due_day", "obligation"])
cal.to_csv(OUT / "compliance_calendar_simulated.csv", index=False)

# Monthly load and exposure
monthly = cal.groupby("period").agg(
    filings=("obligation", "count"),
    prep_days_total=("prep_days_needed", "sum"),
    high_risk_filings=("risk_band", lambda s: (s == "High").sum()),
    cash_linked_inr=("cash_linked_inr", "sum"),
    expected_cost_inr=("expected_penalty_and_interest_inr", "sum"),
    exposure_if_15_days_late_inr=("exposure_if_15_days_late_inr", "sum"),
    max_risk_score=("risk_score_0_100", "max"),
).reset_index()
monthly.to_csv(OUT / "monthly_risk_summary.csv", index=False)

by_obligation = cal.groupby(["obligation", "category", "owner"], as_index=False).agg(
    occurrences=("period", "count"),
    avg_late_probability_pct=("late_probability_pct", "mean"),
    avg_risk_score=("risk_score_0_100", "mean"),
    total_expected_cost_inr=("expected_penalty_and_interest_inr", "sum"),
    total_cash_linked_inr=("cash_linked_inr", "sum"),
).sort_values("avg_risk_score", ascending=False)
by_obligation["avg_late_probability_pct"] = by_obligation["avg_late_probability_pct"].round(1)
by_obligation["avg_risk_score"] = by_obligation["avg_risk_score"].round(1)
by_obligation.to_csv(OUT / "risk_by_obligation.csv", index=False)

by_owner = cal.groupby("owner", as_index=False).agg(
    filings=("obligation", "count"),
    prep_days_total=("prep_days_needed", "sum"),
    high_risk_filings=("risk_band", lambda s: (s == "High").sum()),
    expected_cost_inr=("expected_penalty_and_interest_inr", "sum"),
).sort_values("prep_days_total", ascending=False)
by_owner.to_csv(OUT / "risk_by_owner.csv", index=False)

# Deadline clustering: filings due in days 5-20 window (close plus payroll plus GST)
window = cal[(cal.due_day >= 5) & (cal.due_day <= 20)]
window_share = 100 * len(window) / len(cal)
window_cost_share = 100 * window.expected_penalty_and_interest_inr.sum() / cal.expected_penalty_and_interest_inr.sum()

total_filings = len(cal)
high = (cal.risk_band == "High").sum()
total_expected = cal.expected_penalty_and_interest_inr.sum()
total_exposure_15d = cal.exposure_if_15_days_late_inr.sum()
cs_filings = int((cal.owner == "Company Secretary").sum())
cs_high_medium = int(((cal.owner == "Company Secretary") & (cal.risk_band.isin(["High", "Medium"]))).sum())
top_month = monthly.loc[monthly.expected_cost_inr.idxmax()]
peak_prep = monthly.loc[monthly.prep_days_total.idxmax()]
top_obligations = by_obligation.head(3)
# Scenario: starting prep 5 business days earlier cuts late probability by 40%
# for items with prep >= 5 days (illustrative intervention in simulation).
eligible = cal[cal.prep_days_needed >= 5]
saving = 0.40 * eligible.expected_penalty_and_interest_inr.sum()
# Scenario: backup owner for Company Secretary items cuts their late prob by 30%
cs = cal[cal.owner == "Company Secretary"]
cs_saving = 0.30 * cs.expected_penalty_and_interest_inr.sum()
# Scenario extension (simulated): pull half of September annual-item prep
# (audit and tax) into July and August, smoothing the peak month.
sep = cal[cal.period == peak_prep.period]
sep_annual_prep_days = int(sep.loc[sep.frequency == "annual", "prep_days_needed"].sum())
sep_prep_moved_days = 0.5 * sep_annual_prep_days
sep_prep_after_smoothing_days = int(peak_prep.prep_days_total) - sep_prep_moved_days

summary = pd.DataFrame([{
    "total_filings_12m": total_filings,
    "high_risk_filings": int(high),
    "high_risk_share_pct": round(100 * high / total_filings, 1),
    "total_expected_penalty_interest_inr": round(total_expected, 2),
    "total_exposure_if_each_filing_15_days_late_inr": round(total_exposure_15d, 2),
    "company_secretary_filings": cs_filings,
    "company_secretary_high_or_medium_risk": cs_high_medium,
    "filings_due_day_5_to_20_share_pct": round(window_share, 1),
    "expected_cost_in_day_5_to_20_share_pct": round(window_cost_share, 1),
    "highest_expected_cost_month": top_month.period,
    "highest_expected_cost_month_inr": round(top_month.expected_cost_inr, 2),
    "peak_prep_month": peak_prep.period,
    "peak_prep_days": int(peak_prep.prep_days_total),
    "early_start_scenario_saving_inr": round(saving, 2),
    "early_start_scenario_saving_pct_of_expected": round(100 * saving / total_expected, 1),
    "backup_owner_scenario_saving_inr": round(cs_saving, 2),
    "september_annual_prep_days": sep_annual_prep_days,
    "september_prep_moved_earlier_days": sep_prep_moved_days,
    "september_prep_after_smoothing_days": sep_prep_after_smoothing_days,
}])
summary.to_csv(OUT / "summary.csv", index=False)

top_lines = "\n".join(
    f"- {r.obligation} ({r.owner}): average risk score {r.avg_risk_score:.1f}, average late probability {r.avg_late_probability_pct:.1f}%, expected cost INR {r.total_expected_cost_inr:,.0f} over {int(r.occurrences)} occurrence(s) in the simulated year."
    for r in top_obligations.itertuples()
)

findings = f"""# Findings: Finance Compliance Calendar and Filing Risk Tracker

All data in this project is SIMULATED with a fixed seed (seed {SEED}). It is not Bitscale data and not any real company data. Filing names and due-date patterns are illustrative inputs to the simulation, not legal or tax advice. Figures below are computed by analysis.py from that simulated data.

## Headline

- The simulated 12-month compliance calendar holds {total_filings} filings. {high} of them ({100*high/total_filings:.1f}%) score High risk under the model. Probability-weighted expected penalty and interest is INR {total_expected:,.0f} for the year, while gross exposure if every filing slipped 15 days is INR {total_exposure_15d:,.0f}.
- Expected cost is not a prediction that this amount will be paid. Its use is ranking: it shows where one day of slippage is expensive and where it is cheap. The 15-day exposure figure is the stress view a finance head actually worries about.

## Insight 1: Risk clusters in the same fortnight as month-end close

- {window_share:.1f}% of all filings fall due between day 5 and day 20 of the month, and that window carries {window_cost_share:.1f}% of expected penalty and interest cost. TDS payment, professional tax, GST returns, PF and ESI all compete with the accounting close for the same finance hours.
- A flat reminder system treats every deadline as equal. The tracker shows the binding constraint is capacity in days 5 to 20, so prep for those filings has to start before the month begins, not after close.

## Insight 2: September and October break the monthly rhythm

- The highest expected-cost month is {top_month.period} at INR {top_month.expected_cost_inr:,.0f}, and peak prep load is {peak_prep.period} at {int(peak_prep.prep_days_total)} prep days, against 18 prep days in a plain monthly-cycle month. September and October in the simulation stack audit completion, tax audit, income tax return and ROC filings on top of GST, TDS and payroll.
- Planning only by filing count understates this, because annual filings need 14 to 25 prep days each while monthly filings need 1 to 5. Planning by prep days and expected cost puts senior review time where a delay actually costs money and reputation, and it argues for starting audit and tax work in July, not September.

## Insight 3: A short list drives the risk

{top_lines}

- One low-cost control moves the number materially in the simulation. Starting prep earlier on items needing 5 or more prep days, modelled as a 40% cut in their late probability, saves INR {saving:,.0f} of expected cost ({100*saving/total_expected:.1f}% of the total).
- Company Secretary items tell a different story. They are {cs_filings} filings, {cs_high_medium} of them High or Medium risk, yet a backup owner modelled as a 30% cut in late probability saves only INR {cs_saving:,.0f} of expected penalty. The rupee penalty understates corporate filing risk, because the real cost is diligence findings, director exposure and investor questions. A tracker that only ranks by penalty would deprioritise exactly the filings a founder-led company can least afford to miss.
- The point is not the exact saving. It is that filing risk is concentrated enough that named owners, backups and start dates beat generic reminders.

## Scenario extension (simulated)

- September annual items (statutory audit completion and tax audit report) need {sep_annual_prep_days} of the {int(peak_prep.prep_days_total)} September prep days. Pulling half of that annual prep into July and August moves {sep_prep_moved_days:.1f} prep days out of September and cuts the peak month to {sep_prep_after_smoothing_days:.1f} prep days, before any change to filing deadlines.

## What I would do next with real data

- Replace simulated late probabilities with the actual filing history: planned date, filed date, delay days, penalty paid and root cause for each obligation.
- Link each filing to its source data readiness date, for example sales register freeze for GST or payroll freeze for PF, so the calendar shows the upstream dependency that really causes delay.
- Review the tracker in the monthly close meeting with three columns only: due in next 30 days, owner and backup, and data-ready status. Anything red gets a decision that week.

## Files

- compliance_calendar_simulated.csv: simulated filing-level calendar with risk score and expected cost.
- monthly_risk_summary.csv: filings, prep days, cash linked and expected cost by month.
- risk_by_obligation.csv: risk ranking by obligation.
- risk_by_owner.csv: load and risk by owner team.
- summary.csv: headline computed numbers used above.
"""
(OUT / "findings.md").write_text(findings, encoding="utf-8")
print(summary.to_string(index=False))
print(by_obligation.head(5).to_string(index=False))
print("Wrote outputs to", OUT)
