"""
GTM Data Enrichment Cost and Gross Margin Analyser
SIMULATED DATA ONLY. Fixed seed. No real company data.
Simulates enrichment jobs for a fictional GTM data enrichment SaaS:
records processed, provider waterfall cost, cache hits, match rate,
credits charged, then gross margin and unit economics by plan and job type.
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 99
OUT = Path(__file__).resolve().parent
rng = np.random.default_rng(SEED)

# Plan tiers: price per credit (USD), share of jobs, typical job size
PLANS = {
    "Starter":    {"price_per_credit": 0.10, "share": 0.45, "median_records": 800},
    "Growth":     {"price_per_credit": 0.075, "share": 0.38, "median_records": 4500},
    "Enterprise": {"price_per_credit": 0.05, "share": 0.17, "median_records": 22000},
}
# Job types: credits charged per record, provider cost per attempted record (USD),
# base match rate, cache hit rate. Email finding is cheap; phone and intent cost more.
JOBS = {
    "Email finding":       {"credits": 1, "provider_cost": 0.028, "match": 0.72, "cache": 0.35},
    "Email verification":  {"credits": 1, "provider_cost": 0.012, "match": 0.94, "cache": 0.45},
    "Company enrichment":  {"credits": 2, "provider_cost": 0.045, "match": 0.81, "cache": 0.30},
    "Phone enrichment":    {"credits": 5, "provider_cost": 0.190, "match": 0.58, "cache": 0.12},
    "Intent signal":       {"credits": 3, "provider_cost": 0.100, "match": 0.64, "cache": 0.10},
}
# Waterfall: a second provider is tried on no-match records at extra cost.
WATERFALL_COST_MULTIPLIER = 0.65   # second provider cost as share of first
WATERFALL_RECOVERY = 0.35          # share of no-matches recovered by waterfall

rows = []
for job_id in range(1, 2401):
    month = rng.choice(pd.period_range("2025-01", "2025-12", freq="M").astype(str))
    plan = rng.choice(list(PLANS), p=[v["share"] for v in PLANS.values()])
    job_type = rng.choice(list(JOBS), p=[0.30, 0.22, 0.24, 0.14, 0.10])
    p, j = PLANS[plan], JOBS[job_type]
    records = int(rng.lognormal(mean=np.log(p["median_records"]), sigma=0.7))
    records = max(records, 50)
    cache_rate = np.clip(rng.normal(j["cache"], 0.06), 0.02, 0.85)
    cached = int(records * cache_rate)
    attempted = records - cached
    quality = rng.choice(["good", "average", "poor"], p=[0.55, 0.30, 0.15])
    quality_adj = {"good": 0.03, "average": 0.0, "poor": -0.24}[quality]
    match_rate = np.clip(rng.normal(j["match"] + quality_adj, 0.05), 0.15, 0.99)
    matched_first = attempted * match_rate
    no_match = attempted - matched_first
    recovered = no_match * WATERFALL_RECOVERY
    matched_total = cached + matched_first + recovered  # cached records count as matched
    # Provider cost: first pass on attempted, waterfall pass on no-matches.
    # Small volume discount for Enterprise.
    discount = 0.88 if plan == "Enterprise" else (0.95 if plan == "Growth" else 1.0)
    provider_cost = (attempted * j["provider_cost"]
                     + no_match * j["provider_cost"] * WATERFALL_COST_MULTIPLIER) * discount
    provider_cost *= rng.normal(1.0, 0.06)
    # Infra and support allocation per job (illustrative unit economics inputs)
    infra_cost = 0.0009 * records + 0.35
    # Credits charged only on matched records (common GTM enrichment billing logic)
    credits_charged = matched_total * j["credits"]
    revenue = credits_charged * p["price_per_credit"]
    gross_profit = revenue - provider_cost - infra_cost
    rows.append({
        "job_id": job_id, "month": month, "plan": plan, "job_type": job_type, "input_quality": quality,
        "records": records, "cached_records": cached, "attempted_records": attempted,
        "matched_records": round(matched_total, 1),
        "match_rate_on_attempted_pct": round(100 * (matched_first + recovered) / attempted, 1) if attempted else 0,
        "credits_charged": round(credits_charged, 1),
        "price_per_credit_usd": p["price_per_credit"],
        "revenue_usd": round(revenue, 2),
        "provider_cost_usd": round(provider_cost, 2),
        "infra_cost_usd": round(infra_cost, 2),
        "gross_profit_usd": round(gross_profit, 2),
        "gross_margin_pct": round(100 * gross_profit / revenue, 1) if revenue else 0,
    })

df = pd.DataFrame(rows)
df.to_csv(OUT / "simulated_enrichment_jobs.csv", index=False)

def agg(group_cols):
    g = df.groupby(group_cols, as_index=False).agg(
        jobs=("job_id", "count"), records=("records", "sum"),
        matched_records=("matched_records", "sum"),
        revenue_usd=("revenue_usd", "sum"), provider_cost_usd=("provider_cost_usd", "sum"),
        infra_cost_usd=("infra_cost_usd", "sum"), gross_profit_usd=("gross_profit_usd", "sum"),
    )
    g["gross_margin_pct"] = (100 * g.gross_profit_usd / g.revenue_usd).round(1)
    g["revenue_per_1000_records_usd"] = (1000 * g.revenue_usd / g.records).round(2)
    g["provider_cost_per_1000_records_usd"] = (1000 * g.provider_cost_usd / g.records).round(2)
    g["match_rate_pct"] = (100 * g.matched_records / g.records).round(1)
    g["negative_margin_jobs"] = df.assign(neg=df.gross_profit_usd < 0).groupby(group_cols)["neg"].sum().values
    g["negative_margin_job_share_pct"] = (100 * g.negative_margin_jobs / g.jobs).round(1)
    return g

by_plan = agg(["plan"])
by_job = agg(["job_type"]).sort_values("gross_margin_pct")
by_plan_job = agg(["plan", "job_type"]).sort_values("gross_margin_pct")
by_plan.to_csv(OUT / "margin_by_plan.csv", index=False)
by_job.to_csv(OUT / "margin_by_job_type.csv", index=False)
by_plan_job.to_csv(OUT / "margin_by_plan_and_job_type.csv", index=False)

# Sensitivity: cache hit rate +10 points on attempted share, and provider price +15%
# Recompute provider cost approximation from job-level components.
# Cache scenario: 10% of currently attempted records become cached, saving first-pass
# and waterfall cost on them in proportion to current provider cost per attempted record.
cost_per_attempted = df.provider_cost_usd / df.attempted_records.replace(0, np.nan)
cache_saving = (0.10 * df.attempted_records * cost_per_attempted).sum()
provider_shock_cost = 0.15 * df.provider_cost_usd.sum()

total_rev = df.revenue_usd.sum(); total_gp = df.gross_profit_usd.sum()
total_margin = 100 * total_gp / total_rev
neg_share = 100 * (df.gross_profit_usd < 0).mean()
worst = by_plan_job.iloc[0]; best = by_plan_job.iloc[-1]
phone = by_job[by_job.job_type == "Phone enrichment"].iloc[0]
verify = by_job[by_job.job_type == "Email verification"].iloc[0]
ent = by_plan[by_plan.plan == "Enterprise"].iloc[0]
starter = by_plan[by_plan.plan == "Starter"].iloc[0]
growth = by_plan[by_plan.plan == "Growth"].iloc[0]
# Break-even price per credit for worst cell: revenue needed = provider + infra
worst_credits = df[(df.plan == worst.plan) & (df.job_type == worst.job_type)].credits_charged.sum()
worst_breakeven = (worst.provider_cost_usd + worst.infra_cost_usd) / worst_credits
worst_price = PLANS[worst.plan]["price_per_credit"]
# Scenario extensions (simulated): floor pricing on the worst cell and a
# phone-specific cache lift, using the same cost-per-attempted method above.
worst_cell_loss_usd = -worst.gross_profit_usd
worst_price_rise_to_breakeven_pct = 100 * (worst_breakeven / worst_price - 1)
phone_jobs = df[df.job_type == "Phone enrichment"]
phone_cache_saving = (0.10 * phone_jobs.attempted_records
                      * (phone_jobs.provider_cost_usd / phone_jobs.attempted_records)).sum()
phone_cache_margin_gain_pts = 100 * phone_cache_saving / total_rev

summary = pd.DataFrame([{
    "jobs_simulated": len(df), "records_processed": int(df.records.sum()),
    "revenue_usd": round(total_rev, 2), "gross_profit_usd": round(total_gp, 2),
    "gross_margin_pct": round(total_margin, 1),
    "negative_margin_job_share_pct": round(neg_share, 1),
    "cache_plus10pts_saving_usd": round(cache_saving, 2),
    "cache_plus10pts_margin_gain_pts": round(100 * cache_saving / total_rev, 2),
    "provider_price_plus15pct_cost_usd": round(provider_shock_cost, 2),
    "provider_price_plus15pct_margin_loss_pts": round(100 * provider_shock_cost / total_rev, 2),
    "worst_cell": f"{worst.plan} / {worst.job_type}",
    "worst_cell_margin_pct": worst.gross_margin_pct,
    "worst_cell_breakeven_price_per_credit_usd": round(worst_breakeven, 4),
    "worst_cell_current_price_per_credit_usd": worst_price,
    "worst_cell_loss_eliminated_at_breakeven_usd": round(worst_cell_loss_usd, 2),
    "worst_cell_price_rise_to_breakeven_pct": round(worst_price_rise_to_breakeven_pct, 1),
    "phone_cache_plus10pts_saving_usd": round(phone_cache_saving, 2),
    "phone_cache_plus10pts_margin_gain_pts": round(phone_cache_margin_gain_pts, 2),
}])
summary.to_csv(OUT / "summary.csv", index=False)

findings = f"""# Findings: GTM Data Enrichment Cost and Gross Margin Analyser

All data in this project is SIMULATED with a fixed seed (seed {SEED}). It is not Bitscale data and not any real company data. Prices and provider costs are illustrative inputs. Figures below are computed by analysis.py from that simulated data.

## Headline

- Across {len(df):,} simulated enrichment jobs and {df.records.sum():,.0f} records, revenue is USD {total_rev:,.0f} and gross profit is USD {total_gp:,.0f}, a gross margin of {total_margin:.1f}%. {neg_share:.1f}% of individual jobs lose money at gross level even though the blended margin looks healthy.
- Credits are charged only on matched records in this simulation, while provider cost is paid on every attempted record plus a waterfall second pass on no-matches. That billing rule is where the unit economics are won or lost.

## Insight 1: Blended margin hides the weakest cell

- The worst plan and job-type cell is {worst.plan} / {worst.job_type} at {worst.gross_margin_pct:.1f}% gross margin, with {worst.negative_margin_job_share_pct:.1f}% of its jobs negative. Its break-even price is USD {worst_breakeven:.4f} per credit against a current simulated price of USD {worst_price:.3f} per credit. The best cell, {best.plan} / {best.job_type}, runs at {best.gross_margin_pct:.1f}%.
- A single blended gross margin would never surface this. Pricing, credit multipliers and provider routing have to be set per job type, because a discount that is safe on email verification can wipe out margin on phone enrichment.

## Insight 2: Job type matters more than plan discount

- Phone enrichment runs at {phone.gross_margin_pct:.1f}% gross margin with a {phone.match_rate_pct:.1f}% overall match rate and provider cost of USD {phone.provider_cost_per_1000_records_usd:.2f} per 1,000 records. Email verification runs at {verify.gross_margin_pct:.1f}% margin, {verify.match_rate_pct:.1f}% match rate and USD {verify.provider_cost_per_1000_records_usd:.2f} per 1,000 records.
- By plan, Starter margin is {starter.gross_margin_pct:.1f}%, Growth is {growth.gross_margin_pct:.1f}% and Enterprise is {ent.gross_margin_pct:.1f}%. The Enterprise discount is partly offset by larger jobs spreading fixed infra cost, but it cannot rescue an expensive job type with a low match rate, because unmatched records still incur provider cost and earn no credits.

## Insight 3: Cache is a margin lever, provider price is a margin risk

- Lifting cache hits by 10 percentage points of attempted records saves about USD {cache_saving:,.0f} of provider cost in the simulation, worth {100*cache_saving/total_rev:.2f} points of gross margin. A 15% provider price rise costs about USD {provider_shock_cost:,.0f}, or {100*provider_shock_cost/total_rev:.2f} margin points, with no change in customer price.
- For finance, cache rate and match rate belong in the same monthly pack as revenue. They are not only product metrics. They move gross margin directly, and a provider renegotiation or routing change shows up there before it shows up in churn.

## Scenario extensions (simulated)

- Raising Enterprise phone enrichment from USD {worst_price:.3f} to its USD {worst_breakeven:.4f} break-even per credit is a {worst_price_rise_to_breakeven_pct:.1f}% price rise on that cell and eliminates its USD {worst_cell_loss_usd:,.0f} gross loss, which is why a job-type floor price beats a blanket Enterprise discount.
- Moving 10% of attempted phone enrichment records to cache saves about USD {phone_cache_saving:,.0f} of provider cost, worth {phone_cache_margin_gain_pts:.2f} points of blended gross margin, so phone cache coverage is a targeted margin lever, not only a product metric.

## What I would do next with real data

- Rebuild this at provider level: cost, match rate and recovery rate for each step of the waterfall, so routing can stop when the marginal cost per extra match exceeds the credit value.
- Add customer-level margin to find accounts whose usage mix is structurally unprofitable at their plan price, then test credit multipliers or fair-use limits on the expensive job types.
- Track margin by cohort of credits sold versus credits consumed, so deferred revenue and breakage are not confused with earned gross profit.

## Files

- simulated_enrichment_jobs.csv: simulated job-level revenue, cost and margin.
- margin_by_plan.csv: unit economics by plan tier.
- margin_by_job_type.csv: unit economics by enrichment job type.
- margin_by_plan_and_job_type.csv: the full margin matrix, sorted worst first.
- summary.csv: headline computed numbers used above.
"""
(OUT / "findings.md").write_text(findings, encoding="utf-8")
print(summary.to_string(index=False))
print(by_plan_job.to_string(index=False))
print("Wrote outputs to", OUT)
