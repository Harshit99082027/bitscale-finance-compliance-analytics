# Bitscale Finance and Compliance Intern: Analysis Projects

Three analysis projects built for Harsh's Finance and Compliance intern pitch to Bitscale, an AI GTM and data enrichment SaaS company in Gurugram. Each project is a runnable Python script (pandas and numpy) that generates clearly simulated data with a fixed seed, runs a real analysis, and writes CSV outputs plus a `findings.md` with computed numbers.

## Simulated data statement

Every number in this folder comes from SIMULATED data generated inside the scripts. Nothing here is Bitscale data or any real company data, nobody was contacted, and no external data was used. The projects show method and judgement: what Harsh would build in the first weeks with real billing, product and compliance data, and how he would read the results.

## Index

| # | Project | Folder | Question it answers |
|---|---------|--------|---------------------|
| 1 | SaaS ARR Cohort and Churn Revenue Bridge | `01-saas-arr-cohort-churn-revenue-bridge/` | Is ARR growth carried by retention or bought with new logos, and where does churn actually hurt revenue? |
| 2 | Finance Compliance Calendar and Filing Risk Tracker | `02-finance-compliance-calendar-filing-risk-tracker/` | Where does filing risk concentrate across GST, TDS, payroll, ROC and audit deadlines, and what control fixes it? |
| 3 | GTM Data Enrichment Cost and Gross Margin Analyser | `03-gtm-data-enrichment-cost-gross-margin-analyser/` | Which plan and job-type combinations make or lose gross margin when credits are charged on matches but providers are paid on attempts? |

Each project folder contains `README.md` (simulated data statement, method, key findings with numbers, interview explanation), `analysis.py`, `findings.md`, a `summary.csv` of headline computed numbers, and the detailed CSV outputs. Re-run any project with `python3 analysis.py` inside its folder. Seeds are fixed, so outputs reproduce exactly.

## Headline findings (all simulated)

1. SaaS ARR Cohort and Churn Revenue Bridge: ARR grows 66.2% in 2025 to USD 13,100,815, yet average cohort net revenue retention is 96.7% at 12 months, so growth depends on new logos. SMB is 730 customers but 9.9% of ARR, Enterprise is 127 customers and 58.0% of ARR, and 40.1% of SMB churn happens within 3 months.
2. Finance Compliance Calendar and Filing Risk Tracker: 104 filings in the simulated year, 11 High risk, expected penalty and interest of INR 45,556 against INR 464,570 exposure if every filing slipped 15 days. 92.3% of filings fall due between day 5 and day 20, on top of month-end close, and September needs 76 prep days against 18 in a plain month.
3. GTM Data Enrichment Cost and Gross Margin Analyser: blended gross margin is 46.8% on USD 1,876,447 simulated revenue, but Enterprise phone enrichment is minus 2.6% margin with a break-even of USD 0.0513 per credit against a USD 0.050 price. Ten points more cache is worth 5.23 margin points; a 15% provider price rise costs 7.84 points.

## Suggested CV bullets (label simulated wherever used)

SaaS ARR Cohort and Churn Revenue Bridge (simulated data)
- Built a monthly ARR bridge and cohort revenue retention model in Python; showed 66.2% ARR growth resting on new logos with 12-month net revenue retention of 96.7%, and leakage of 29.2% of gross adds.
- Found SMB at 9.9% of ARR despite most customers and 40.1% of SMB churn inside 3 months, pointing retention effort at onboarding and Enterprise revenue risk rather than logo counts.

Finance Compliance Calendar and Filing Risk Tracker (simulated data)
- Built a 104-filing compliance calendar with filing risk scores, expected penalty and interest of INR 45,556 and 15-day slip exposure of INR 464,570 across GST, TDS, payroll, ROC and audit obligations.
- Showed 92.3% of filings due between day 5 and day 20 against month-end close and a 76 prep-day September peak, with earlier prep starts cutting expected cost by 21.8% in scenario analysis.

GTM Data Enrichment Cost and Gross Margin Analyser (simulated data)
- Modelled enrichment unit economics across 2,400 simulated jobs; blended gross margin of 46.8% hid Enterprise phone enrichment at minus 2.6% margin, below its USD 0.0513 per credit break-even.
- Quantified margin levers for GTM data enrichment pricing: 10 points more cache worth 5.23 margin points, a 15% provider price rise costing 7.84 points, supporting job-type credit multipliers over blanket plan discounts.

## Keywords covered honestly

SaaS metrics, ARR, churn, cohort revenue, compliance calendar, filing risk, gross margin, unit economics, GTM data enrichment. Each term maps to a computed output in the project folders, not to a claim about real company performance.
