# SaaS ARR Cohort and Churn Revenue Bridge

## Simulated data statement

All data in this project is SIMULATED with a fixed seed (seed 42) in `analysis.py`. It is not Bitscale data, not any real company data, and no customer in it exists. The point is to show the method a finance intern would use on real SaaS metrics once given access to billing and CRM data.

## What this project does

It builds a monthly customer panel for a fictional B2B SaaS company across SMB, Mid-Market and Enterprise segments, with cohorts acquired from Jan 2023 to Dec 2025. Each customer-month is classified as new, expansion, contraction or churn. From that panel it produces:

- A monthly ARR bridge: starting ARR plus new plus expansion minus contraction minus churn equals ending ARR, with a SaaS quick ratio.
- Cohort revenue retention and logo retention at 3, 6 and 12 months of cohort age.
- Segment ARR share, average ARR and early churn, where early means churn within the first 3 months.

Run it with `python3 analysis.py`. It uses pandas and numpy and writes the CSV outputs and `findings.md` in this folder.

## Method in brief

- Starting ARR per customer is drawn by segment, with Enterprise accounts far larger than SMB accounts, because that size gap is what makes logo churn and revenue churn tell different stories.
- Monthly churn hazard is higher in months 1 to 3 to model onboarding risk, and surviving accounts expand or contract each month.
- Net revenue retention for a cohort is cohort ARR at a given age divided by cohort starting ARR. It includes expansion, contraction and churn, so a figure below 100% means the cohort shrinks in revenue terms even before counting new logos.
- The bridge reconciles exactly every month. There is no unexplained residual, which is the control a finance team needs before trusting SaaS metrics in a board pack.

## Key findings (simulated numbers)

- Simulated ARR grew from USD 7,882,987 in Dec 2024 to USD 13,100,815 in Dec 2025, growth of 66.2%. The 2025 bridge is new ARR USD 5,211,255 plus expansion USD 2,158,302, minus contraction USD 902,267 and churn USD 1,249,462. Leakage ate 29.2% of gross adds and the 2025 quick ratio is 3.42.
- Average cohort net revenue retention is 96.2% at 6 months and 96.7% at 12 months, against 73.0% logo retention at 12 months. Growth is bought with new logos, not carried by the retained base. If acquisition slows, there is no expansion engine underneath to hold growth up.
- SMB supplied 730 of the customers acquired but only 9.9% of Dec 2025 ARR, at USD 2,879 average active ARR. Enterprise supplied 127 customers and 58.0% of ARR, at USD 65,479 on average. Counting churned logos overstates SMB risk and understates the revenue risk of one Enterprise loss.
- 40.1% of churned SMB customers left within 3 months, removing USD 304,181 of ARR across the simulated period. The cheapest ARR in this business is an SMB customer who survives onboarding, not a new logo bought to replace one.

- Scenario extensions (simulated): closing the mature-cohort gap to 100% net revenue retention at 12 months retains USD 343,261 more ARR across 24 mature cohorts, and one average active Enterprise account (USD 65,479) equals 22.7 average active SMB accounts (USD 2,879), so retention targets and save plays should be revenue weighted by segment.
Full detail is in `findings.md`, with `arr_bridge_monthly.csv`, `cohort_retention.csv`, `segment_summary.csv` and `summary.csv` as the computed outputs.

## How I would explain it in an interview

"I built this on simulated data to practise the exact pack I would want to own as a finance intern. The headline growth looks strong at 66%, but the bridge shows why I would not stop there. Cohort net revenue retention is 96.7% at 12 months, so each cohort is worth less after a year than at signing. That means growth depends on new logos every quarter. The second thing I would flag is segment mix. SMB is most of the customers but under 10% of ARR, while Enterprise is 58% of ARR, so I would report churn in revenue terms by segment, not as a logo count. And because 40% of SMB churn happens in the first 3 months, I would ask customer success for time to first value by cohort, because fixing onboarding is cheaper than replacing that ARR through sales. With real data, my first job would be reconciling this bridge to billed ARR in the monthly close so finance, sales and the board are arguing from one number."

If asked what I would do next: split gross and net revenue retention by segment and acquisition channel, join churn month to usage and payment failure data to separate voluntary churn from failed payments, and forecast ARR under a slower new-logo scenario to show how much retention has to improve to hold the growth rate.

## Skills and keywords shown

SaaS metrics, ARR bridge, churn, cohort revenue retention, net revenue retention, quick ratio, segment unit economics, Python with pandas and numpy, reconciliation discipline.
