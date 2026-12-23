"""
SaaS ARR Cohort and Churn Revenue Bridge
SIMULATED DATA ONLY. Fixed seed. No real company data.
Generates monthly customer cohorts for a fictional B2B SaaS firm,
then builds an ARR bridge, cohort revenue retention, and churn analysis.
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
OUT = Path(__file__).resolve().parent
rng = np.random.default_rng(SEED)

# --- Simulate cohorts: Jan 2023 to Dec 2025 acquisition, tracked to Dec 2025 ---
# The 2023 cohorts form the opening book so 2025 growth is measured on a real base.
months = pd.period_range("2023-01", "2025-12", freq="M")
segments = {
    # segment: (share, median starting ARR USD, monthly churn hazard, monthly expansion mean)
    "SMB":        (0.58,  2400, 0.028, 0.004),
    "Mid-Market": (0.32, 12000, 0.014, 0.009),
    "Enterprise": (0.10, 48000, 0.006, 0.012),
}

rows = []
cid = 0
for mi, cohort in enumerate(months):
    # New logos grow over time, with noise
    n_new = int(round(24 * (1.018 ** mi) * rng.normal(1.0, 0.08)))
    for _ in range(n_new):
        cid += 1
        seg = rng.choice(list(segments), p=[v[0] for v in segments.values()])
        _, median_arr, churn_h, exp_mean = segments[seg]
        start_arr = float(rng.lognormal(mean=np.log(median_arr), sigma=0.45))
        arr = start_arr
        alive = True
        for age in range(0, len(months) - mi):
            period = months[mi + age]
            if age == 0:
                event, delta = "new", arr
            elif not alive:
                event, delta = "churned_prior", 0.0
                arr = 0.0
            else:
                # Churn hazard is higher in months 1-3 (onboarding risk)
                hazard = churn_h * (1.8 if age <= 3 else 1.0)
                if rng.random() < hazard:
                    event, delta = "churn", -arr
                    arr = 0.0
                    alive = False
                else:
                    growth = rng.normal(exp_mean, 0.03)
                    delta = arr * growth
                    arr = max(arr + delta, 100.0)
                    event = "expansion" if delta >= 0 else "contraction"
            rows.append({
                "customer_id": cid, "segment": seg,
                "cohort_month": str(cohort), "period": str(period),
                "age_months": age, "arr_usd": round(arr, 2),
                "event": event, "delta_arr_usd": round(delta, 2),
                "starting_arr_usd": round(start_arr, 2),
            })

df = pd.DataFrame(rows)
df.to_csv(OUT / "simulated_customer_months.csv", index=False)

# --- ARR bridge by calendar month ---
bridge = []
prev_arr = 0.0
for period in months:
    p = str(period)
    sub = df[df.period == p]
    new = sub.loc[sub.event == "new", "delta_arr_usd"].sum()
    expansion = sub.loc[sub.event == "expansion", "delta_arr_usd"].sum()
    contraction = sub.loc[sub.event == "contraction", "delta_arr_usd"].sum()  # negative
    churn = sub.loc[sub.event == "churn", "delta_arr_usd"].sum()              # negative
    ending = sub["arr_usd"].sum()
    bridge.append({
        "period": p, "starting_arr_usd": round(prev_arr, 2),
        "new_arr_usd": round(new, 2), "expansion_arr_usd": round(expansion, 2),
        "contraction_arr_usd": round(contraction, 2), "churn_arr_usd": round(churn, 2),
        "ending_arr_usd": round(ending, 2),
        "net_new_arr_usd": round(ending - prev_arr, 2),
        "quick_ratio": round((new + expansion) / abs(contraction + churn), 2) if (contraction + churn) != 0 else np.nan,
    })
    prev_arr = ending
bridge = pd.DataFrame(bridge)
bridge.to_csv(OUT / "arr_bridge_monthly.csv", index=False)

# --- Cohort revenue retention: ARR at age 6 and 12 vs cohort starting ARR ---
cohort_rows = []
for cohort, g in df.groupby("cohort_month"):
    start = g[g.age_months == 0]["arr_usd"].sum()
    n_start = (g.age_months == 0).sum()
    rec = {"cohort_month": cohort, "customers_at_start": int(n_start),
           "starting_arr_usd": round(start, 2)}
    for age in (3, 6, 12):
        sub = g[g.age_months == age]
        if len(sub):
            rec[f"arr_age_{age}m_usd"] = round(sub["arr_usd"].sum(), 2)
            rec[f"net_revenue_retention_{age}m_pct"] = round(100 * sub["arr_usd"].sum() / start, 1)
            rec[f"logo_retention_{age}m_pct"] = round(100 * (sub["arr_usd"] > 0).mean(), 1)
    cohort_rows.append(rec)
cohorts = pd.DataFrame(cohort_rows)
cohorts.to_csv(OUT / "cohort_retention.csv", index=False)

# --- Segment summary at Dec 2025 and 12-month churn ---
final = df[df.period == "2025-12"]
seg_rows = []
for seg, g in df.groupby("segment"):
    customers = g.customer_id.nunique()
    churned = g[g.event == "churn"].customer_id.nunique()
    churned_arr = -g.loc[g.event == "churn", "delta_arr_usd"].sum()
    # Early churn: churned within first 3 months of life
    early = g[(g.event == "churn") & (g.age_months <= 3)].customer_id.nunique()
    seg_rows.append({
        "segment": seg, "customers_acquired": int(customers),
        "customers_active_dec2025": int((final[final.segment == seg]["arr_usd"] > 0).sum()),
        "arr_dec2025_usd": round(final[final.segment == seg]["arr_usd"].sum(), 2),
        "share_of_arr_dec2025_pct": round(100 * final[final.segment == seg]["arr_usd"].sum() / final["arr_usd"].sum(), 1),
        "customers_churned_total": int(churned),
        "churned_arr_total_usd": round(churned_arr, 2),
        "early_churn_share_of_churned_customers_pct": round(100 * early / churned, 1) if churned else 0.0,
        "avg_arr_active_dec2025_usd": round(final[(final.segment == seg) & (final.arr_usd > 0)]["arr_usd"].mean(), 2),
    })
seg = pd.DataFrame(seg_rows)
seg.to_csv(OUT / "segment_summary.csv", index=False)

# --- Headline numbers for findings ---
arr_start_2025 = bridge.loc[bridge.period == "2024-12", "ending_arr_usd"].iloc[0]
arr_end_2025 = bridge.loc[bridge.period == "2025-12", "ending_arr_usd"].iloc[0]
b2025 = bridge[bridge.period >= "2025-01"]
new_2025 = b2025.new_arr_usd.sum(); exp_2025 = b2025.expansion_arr_usd.sum()
con_2025 = b2025.contraction_arr_usd.sum(); chu_2025 = b2025.churn_arr_usd.sum()
leakage_pct = 100 * abs(con_2025 + chu_2025) / (new_2025 + exp_2025)
# Mature cohorts with 12m data
mature = cohorts.dropna(subset=["net_revenue_retention_12m_pct"])
nrr12 = mature.net_revenue_retention_12m_pct.mean()
logo12 = mature.logo_retention_12m_pct.mean()
nrr6 = cohorts.dropna(subset=["net_revenue_retention_6m_pct"]).net_revenue_retention_6m_pct.mean()
smb = seg[seg.segment == "SMB"].iloc[0]; ent = seg[seg.segment == "Enterprise"].iloc[0]
mid = seg[seg.segment == "Mid-Market"].iloc[0]
# Counterfactual: halving SMB early churn hazard is approximated by saving
# half of SMB churned ARR that churned early. Compute that ARR directly.
smb_early_churn_arr = -df[(df.segment == "SMB") & (df.event == "churn") & (df.age_months <= 3)]["delta_arr_usd"].sum()
quick_2025 = (new_2025 + exp_2025) / abs(con_2025 + chu_2025)
# Scenario extensions (simulated): closing the mature-cohort 12-month NRR gap
# to 100% and the revenue equivalence of one average Enterprise account.
mature_start_arr = mature.starting_arr_usd.sum()
mature_arr_12m = mature.arr_age_12m_usd.sum()
nrr_gap_to_100_usd = mature_start_arr - mature_arr_12m
enterprise_to_smb_avg_arr_ratio = ent.avg_arr_active_dec2025_usd / smb.avg_arr_active_dec2025_usd

summary = pd.DataFrame([{
    "arr_dec2024_usd": arr_start_2025, "arr_dec2025_usd": arr_end_2025,
    "arr_growth_2025_pct": round(100 * (arr_end_2025 / arr_start_2025 - 1), 1),
    "new_arr_2025_usd": round(new_2025, 2), "expansion_arr_2025_usd": round(exp_2025, 2),
    "contraction_arr_2025_usd": round(con_2025, 2), "churn_arr_2025_usd": round(chu_2025, 2),
    "leakage_share_of_gross_adds_2025_pct": round(leakage_pct, 1),
    "quick_ratio_2025": round(quick_2025, 2),
    "avg_nrr_6m_pct": round(nrr6, 1), "avg_nrr_12m_pct": round(nrr12, 1),
    "avg_logo_retention_12m_pct": round(logo12, 1),
    "smb_early_churn_arr_total_usd": round(smb_early_churn_arr, 2),
    "mature_cohort_starting_arr_usd": round(mature_start_arr, 2),
    "mature_cohort_arr_12m_usd": round(mature_arr_12m, 2),
    "nrr_gap_to_100pct_usd": round(nrr_gap_to_100_usd, 2),
    "enterprise_to_smb_avg_arr_ratio": round(enterprise_to_smb_avg_arr_ratio, 1),
    "smb_early_churn_half_saved_usd": round(smb_early_churn_arr / 2, 2),
}])
summary.to_csv(OUT / "summary.csv", index=False)

findings = f"""# Findings: SaaS ARR Cohort and Churn Revenue Bridge

All data in this project is SIMULATED with a fixed seed (seed {SEED}). It is not Bitscale data and not any real company data. Figures below are computed by analysis.py from that simulated data.

## Headline

- Simulated ARR grew from USD {arr_start_2025:,.0f} in Dec 2024 to USD {arr_end_2025:,.0f} in Dec 2025, growth of {100*(arr_end_2025/arr_start_2025-1):.1f}% in 2025.
- The 2025 bridge is: new ARR USD {new_2025:,.0f} plus expansion USD {exp_2025:,.0f}, minus contraction USD {abs(con_2025):,.0f} and churn USD {abs(chu_2025):,.0f}. Leakage ate {leakage_pct:.1f}% of gross adds, giving a SaaS quick ratio of {quick_2025:.2f} for 2025.

## Insight 1: Growth is bought, not retained

- Average cohort net revenue retention is {nrr6:.1f}% at 6 months and {nrr12:.1f}% at 12 months, while average logo retention at 12 months is {logo12:.1f}%. A cohort is worth less after a year than on day one, so expansion inside the base is not covering churn and contraction.
- That means the headline ARR growth depends on new logos. If new-logo acquisition slows, there is no retained-base engine to carry growth. For a finance team, the forecast question changes from how many logos sales will add to what retention must be for growth to survive a weak acquisition quarter.

## Insight 2: SMB volume hides Enterprise value

- SMB is {smb.customers_acquired:.0f} of the customers acquired but only {smb.share_of_arr_dec2025_pct:.1f}% of Dec 2025 ARR, at an average active ARR of USD {smb.avg_arr_active_dec2025_usd:,.0f}. Enterprise is {ent.customers_acquired:.0f} customers and {ent.share_of_arr_dec2025_pct:.1f}% of ARR, at USD {ent.avg_arr_active_dec2025_usd:,.0f} on average. Mid-Market sits between at {mid.share_of_arr_dec2025_pct:.1f}% of ARR.
- Reporting churn as a customer count therefore overstates SMB importance and understates the revenue risk of losing one Enterprise account. Cohort revenue, not logo count, is the right unit for the bridge.

## Insight 3: Churn is an onboarding problem in SMB

- {smb.early_churn_share_of_churned_customers_pct:.1f}% of churned SMB customers left within their first 3 months, and early SMB churn removed USD {smb_early_churn_arr:,.0f} of ARR across the simulated period. Saving half of that early churned ARR is worth roughly USD {smb_early_churn_arr/2:,.0f} of retained ARR before any expansion on those accounts.
- The cheapest ARR in this simulated business is not a new logo. It is a month 1 to 3 SMB customer who reaches first value. That points finance and customer success at onboarding milestones and time to first value, not only at acquisition spend.

## Scenario extensions (simulated)

- Closing the mature-cohort gap to 100% net revenue retention at 12 months would retain USD {nrr_gap_to_100_usd:,.0f} more ARR across the {len(mature)} mature cohorts (starting ARR USD {mature_start_arr:,.0f} against USD {mature_arr_12m:,.0f} at 12 months), which is the prize for segment-level retention targets in the monthly close pack.
- One average active Enterprise account at USD {ent.avg_arr_active_dec2025_usd:,.0f} equals {enterprise_to_smb_avg_arr_ratio:.1f} average active SMB accounts at USD {smb.avg_arr_active_dec2025_usd:,.0f}, so a revenue-weighted Enterprise save play protects far more ARR than a logo-count churn target.

## What I would do next with real data

- Split net revenue retention and gross revenue retention by segment and by acquisition channel, because the blended cohort figure hides where expansion actually works.
- Tie churn month to billing and usage events to test whether early churn follows a failed payment, a seat reduction, or no usage at all. Each cause has a different finance fix.
- Put the bridge into the monthly close pack so new, expansion, contraction and churn reconcile to billed ARR every month, with no unexplained residual.

## Files

- simulated_customer_months.csv: simulated customer-month panel.
- arr_bridge_monthly.csv: monthly ARR bridge with quick ratio.
- cohort_retention.csv: cohort revenue and logo retention at 3, 6 and 12 months.
- segment_summary.csv: segment ARR, churn and early churn.
- summary.csv: headline computed numbers used above.
"""
(OUT / "findings.md").write_text(findings, encoding="utf-8")
print(summary.to_string(index=False))
print(seg.to_string(index=False))
print("Wrote outputs to", OUT)
