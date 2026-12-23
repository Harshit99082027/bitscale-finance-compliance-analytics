# Findings: Finance Compliance Calendar and Filing Risk Tracker

All data in this project is SIMULATED with a fixed seed (seed 7). It is not Bitscale data and not any real company data. Filing names and due-date patterns are illustrative inputs to the simulation, not legal or tax advice. Figures below are computed by analysis.py from that simulated data.

## Headline

- The simulated 12-month compliance calendar holds 104 filings. 11 of them (10.6%) score High risk under the model. Probability-weighted expected penalty and interest is INR 45,556 for the year, while gross exposure if every filing slipped 15 days is INR 464,570.
- Expected cost is not a prediction that this amount will be paid. Its use is ranking: it shows where one day of slippage is expensive and where it is cheap. The 15-day exposure figure is the stress view a finance head actually worries about.

## Insight 1: Risk clusters in the same fortnight as month-end close

- 92.3% of all filings fall due between day 5 and day 20 of the month, and that window carries 94.7% of expected penalty and interest cost. TDS payment, professional tax, GST returns, PF and ESI all compete with the accounting close for the same finance hours.
- A flat reminder system treats every deadline as equal. The tracker shows the binding constraint is capacity in days 5 to 20, so prep for those filings has to start before the month begins, not after close.

## Insight 2: September and October break the monthly rhythm

- The highest expected-cost month is 2026-09 at INR 9,158, and peak prep load is 2026-09 at 76 prep days, against 18 prep days in a plain monthly-cycle month. September and October in the simulation stack audit completion, tax audit, income tax return and ROC filings on top of GST, TDS and payroll.
- Planning only by filing count understates this, because annual filings need 14 to 25 prep days each while monthly filings need 1 to 5. Planning by prep days and expected cost puts senior review time where a delay actually costs money and reputation, and it argues for starting audit and tax work in July, not September.

## Insight 3: A short list drives the risk

- Income tax return (Finance): average risk score 37.3, average late probability 16.2%, expected cost INR 810 over 1 occurrence(s) in the simulated year.
- Advance tax instalment (Finance): average risk score 32.0, average late probability 13.4%, expected cost INR 10,144 over 4 occurrence(s) in the simulated year.
- Statutory audit completion (Finance): average risk score 31.5, average late probability 14.4%, expected cost INR 0 over 1 occurrence(s) in the simulated year.

- One low-cost control moves the number materially in the simulation. Starting prep earlier on items needing 5 or more prep days, modelled as a 40% cut in their late probability, saves INR 9,920 of expected cost (21.8% of the total).
- Company Secretary items tell a different story. They are 10 filings, 3 of them High or Medium risk, yet a backup owner modelled as a 30% cut in late probability saves only INR 151 of expected penalty. The rupee penalty understates corporate filing risk, because the real cost is diligence findings, director exposure and investor questions. A tracker that only ranks by penalty would deprioritise exactly the filings a founder-led company can least afford to miss.
- The point is not the exact saving. It is that filing risk is concentrated enough that named owners, backups and start dates beat generic reminders.

## Scenario extension (simulated)

- September annual items (statutory audit completion and tax audit report) need 43 of the 76 September prep days. Pulling half of that annual prep into July and August moves 21.5 prep days out of September and cuts the peak month to 54.5 prep days, before any change to filing deadlines.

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
