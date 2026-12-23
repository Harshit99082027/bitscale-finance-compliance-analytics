# Findings: GTM Data Enrichment Cost and Gross Margin Analyser

All data in this project is SIMULATED with a fixed seed (seed 99). It is not Bitscale data and not any real company data. Prices and provider costs are illustrative inputs. Figures below are computed by analysis.py from that simulated data.

## Headline

- Across 2,400 simulated enrichment jobs and 19,137,929 records, revenue is USD 1,876,447 and gross profit is USD 877,762, a gross margin of 46.8%. 2.2% of individual jobs lose money at gross level even though the blended margin looks healthy.
- Credits are charged only on matched records in this simulation, while provider cost is paid on every attempted record plus a waterfall second pass on no-matches. That billing rule is where the unit economics are won or lost.

## Insight 1: Blended margin hides the weakest cell

- The worst plan and job-type cell is Enterprise / Phone enrichment at -2.6% gross margin, with 54.5% of its jobs negative. Its break-even price is USD 0.0513 per credit against a current simulated price of USD 0.050 per credit. The best cell, Starter / Email verification, runs at 91.6%.
- A single blended gross margin would never surface this. Pricing, credit multipliers and provider routing have to be set per job type, because a discount that is safe on email verification can wipe out margin on phone enrichment.

## Insight 2: Job type matters more than plan discount

- Phone enrichment runs at 13.5% gross margin with a 74.2% overall match rate and provider cost of USD 196.55 per 1,000 records. Email verification runs at 87.5% margin, 97.6% match rate and USD 6.17 per 1,000 records.
- By plan, Starter margin is 63.3%, Growth is 53.1% and Enterprise is 39.4%. The Enterprise discount is partly offset by larger jobs spreading fixed infra cost, but it cannot rescue an expensive job type with a low match rate, because unmatched records still incur provider cost and earn no credits.

## Insight 3: Cache is a margin lever, provider price is a margin risk

- Lifting cache hits by 10 percentage points of attempted records saves about USD 98,062 of provider cost in the simulation, worth 5.23 points of gross margin. A 15% provider price rise costs about USD 147,093, or 7.84 margin points, with no change in customer price.
- For finance, cache rate and match rate belong in the same monthly pack as revenue. They are not only product metrics. They move gross margin directly, and a provider renegotiation or routing change shows up there before it shows up in churn.

## Scenario extensions (simulated)

- Raising Enterprise phone enrichment from USD 0.050 to its USD 0.0513 break-even per credit is a 2.6% price rise on that cell and eliminates its USD 7,360 gross loss, which is why a job-type floor price beats a blanket Enterprise discount.
- Moving 10% of attempted phone enrichment records to cache saves about USD 49,964 of provider cost, worth 2.66 points of blended gross margin, so phone cache coverage is a targeted margin lever, not only a product metric.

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
