# GTM Data Enrichment Cost and Gross Margin Analyser

## Simulated data statement

All data in this project is SIMULATED with a fixed seed (seed 99) in `analysis.py`. It is not Bitscale data, not any real company data, and the prices, credit multipliers and provider costs are illustrative inputs chosen to model how GTM data enrichment unit economics behave.

## What this project does

It simulates 2,400 enrichment jobs across three plan tiers (Starter, Growth, Enterprise) and five job types: email finding, email verification, company enrichment, phone enrichment and intent signal. For each job it models records processed, cache hits, match rate including poor-quality input lists, a provider waterfall second pass on no-matches, credits charged only on matched records, revenue, provider cost, infra cost and gross profit. It then reports gross margin and unit economics by plan, by job type and by the full plan and job-type matrix, plus sensitivity to cache rate and provider price.

Run it with `python3 analysis.py`. It uses pandas and numpy and writes the CSV outputs and `findings.md` in this folder.

## Method in brief

- The core billing rule modelled is credits charged on matched records only, while provider cost is paid on every attempted record plus a waterfall pass on no-matches. That asymmetry is where enrichment gross margin is won or lost.
- Cached records earn credits at no provider cost, so cache hit rate is treated as a margin lever, not only a product metric.
- Input list quality varies by job. Poor-quality lists match far less, still incur provider cost, and are what push individual jobs negative even when the blended margin is positive.
- Break-even price per credit for a cell is total provider plus infra cost divided by credits charged, compared with the plan price per credit.

## Key findings (simulated numbers)

- Across 2,400 simulated jobs and 19,137,929 records, revenue is USD 1,876,447 and gross profit is USD 877,762, a gross margin of 46.8%. Even so, 2.2% of individual jobs lose money at gross level. Blended margin alone would hide that.
- The weakest cell is Enterprise phone enrichment at minus 2.6% gross margin, with 54.5% of its jobs negative. Its break-even price is USD 0.0513 per credit against a simulated Enterprise price of USD 0.050 per credit. The Enterprise discount that is safe on email verification, at 85.9% margin in that tier, loses money on phone data.
- Job type matters more than plan discount. Phone enrichment runs at 13.5% gross margin with a 74.2% match rate and provider cost of USD 196.55 per 1,000 records. Email verification runs at 87.5% margin, 97.6% match rate and USD 6.17 per 1,000 records. By plan, Starter margin is 63.3%, Growth 53.1% and Enterprise 39.4%.
- Cache and provider price move margin directly. Lifting cache hits by 10 percentage points of attempted records saves about USD 98,062, worth 5.23 points of gross margin. A 15% provider price rise costs about USD 147,093, or 7.84 margin points, with no change in customer price.

- Scenario extensions (simulated): lifting Enterprise phone enrichment to its USD 0.0513 break-even is a 2.6% price rise on that cell and eliminates its USD 7,360 gross loss; moving 10% of attempted phone records to cache saves about USD 49,964, worth 2.66 points of blended gross margin.
Full detail is in `findings.md`, with `simulated_enrichment_jobs.csv`, `margin_by_plan.csv`, `margin_by_job_type.csv`, `margin_by_plan_and_job_type.csv` and `summary.csv` as the computed outputs.

## How I would explain it in an interview

"I modelled the unit economics of a GTM data enrichment product on simulated data, because that is the margin question a finance team at a company like this lives with. Credits are charged on matched records, but providers are paid on attempted records plus a waterfall pass, so match rate and cache rate are finance variables, not just product metrics. The blended gross margin is 46.8%, which looks fine, but the matrix shows Enterprise phone enrichment is actually negative at minus 2.6%, because the plan discount meets the most expensive data type with the lowest match rate. Email verification at the same tier is 85.9% margin, so one blended number would lead to the wrong pricing decision. I also ran sensitivities: 10 points more cache is worth about 5 points of margin, while a 15% provider price rise takes away nearly 8 points. With real data, I would rebuild this at provider level to find where the waterfall should stop, when the marginal cost of one more match exceeds the credit value, and I would add customer-level margin to spot accounts whose usage mix is unprofitable at their plan price."

If asked what I would recommend: raise the credit multiplier or set a floor price for phone enrichment on discounted tiers, route poor-quality lists to cheaper providers first or price by expected match rate, and put cache rate, match rate and margin by job type into the monthly finance pack next to revenue.

## Skills and keywords shown

GTM data enrichment, gross margin analysis, unit economics, credit pricing and break-even analysis, provider waterfall cost, cache and match rate sensitivity, Python with pandas and numpy.
