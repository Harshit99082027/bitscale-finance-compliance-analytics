# Findings: SaaS ARR Cohort and Churn Revenue Bridge

All data in this project is SIMULATED with a fixed seed (seed 42). It is not Bitscale data and not any real company data. Figures below are computed by analysis.py from that simulated data.

## Headline

- Simulated ARR grew from USD 7,882,987 in Dec 2024 to USD 13,100,815 in Dec 2025, growth of 66.2% in 2025.
- The 2025 bridge is: new ARR USD 5,211,255 plus expansion USD 2,158,302, minus contraction USD 902,267 and churn USD 1,249,462. Leakage ate 29.2% of gross adds, giving a SaaS quick ratio of 3.42 for 2025.

## Insight 1: Growth is bought, not retained

- Average cohort net revenue retention is 96.2% at 6 months and 96.7% at 12 months, while average logo retention at 12 months is 73.0%. A cohort is worth less after a year than on day one, so expansion inside the base is not covering churn and contraction.
- That means the headline ARR growth depends on new logos. If new-logo acquisition slows, there is no retained-base engine to carry growth. For a finance team, the forecast question changes from how many logos sales will add to what retention must be for growth to survive a weak acquisition quarter.

## Insight 2: SMB volume hides Enterprise value

- SMB is 730 of the customers acquired but only 9.9% of Dec 2025 ARR, at an average active ARR of USD 2,879. Enterprise is 127 customers and 58.0% of ARR, at USD 65,479 on average. Mid-Market sits between at 32.1% of ARR.
- Reporting churn as a customer count therefore overstates SMB importance and understates the revenue risk of losing one Enterprise account. Cohort revenue, not logo count, is the right unit for the bridge.

## Insight 3: Churn is an onboarding problem in SMB

- 40.1% of churned SMB customers left within their first 3 months, and early SMB churn removed USD 304,181 of ARR across the simulated period. Saving half of that early churned ARR is worth roughly USD 152,091 of retained ARR before any expansion on those accounts.
- The cheapest ARR in this simulated business is not a new logo. It is a month 1 to 3 SMB customer who reaches first value. That points finance and customer success at onboarding milestones and time to first value, not only at acquisition spend.

## Scenario extensions (simulated)

- Closing the mature-cohort gap to 100% net revenue retention at 12 months would retain USD 343,261 more ARR across the 24 mature cohorts (starting ARR USD 8,052,522 against USD 7,709,261 at 12 months), which is the prize for segment-level retention targets in the monthly close pack.
- One average active Enterprise account at USD 65,479 equals 22.7 average active SMB accounts at USD 2,879, so a revenue-weighted Enterprise save play protects far more ARR than a logo-count churn target.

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
