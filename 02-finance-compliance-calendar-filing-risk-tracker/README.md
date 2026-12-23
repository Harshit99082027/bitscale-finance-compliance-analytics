# Finance Compliance Calendar and Filing Risk Tracker

## Simulated data statement

All data in this project is SIMULATED with a fixed seed (seed 7) in `analysis.py`. It is not Bitscale data and not any real company data. Filing names and due-date patterns are illustrative inputs to the simulation, not legal or tax advice. Any real compliance calendar must be checked against current law, the company's registrations and its advisors before use.

## What this project does

It builds a 12-month compliance calendar for a fictional Indian SaaS company covering GST, TDS, advance tax, income tax, PF, ESI, professional tax, ROC filings, board and audit items, FEMA reporting checks and an internal MSME vendor payment review. Each filing gets an owner, prep days needed, a modelled late probability, expected penalty and interest cost, gross exposure if it slips 15 days, and a filing risk score from 0 to 100.

Run it with `python3 analysis.py`. It uses pandas and numpy and writes the CSV outputs and `findings.md` in this folder.

## Method in brief

- Late probability starts from a base rate per obligation and rises when the due date falls in the month-end close window, in the September to October audit and tax cluster, or where one owner has no backup.
- Expected cost is probability weighted penalty plus illustrative interest on cash linked to the filing, such as GST and TDS payments. It is a ranking tool, not a forecast of penalties that will be paid.
- Exposure if 15 days late is the stress view: full penalty plus interest on the linked cash. Finance heads plan against the stress view and prioritise with the expected view.
- The risk score blends late probability, prep load, cash at stake and penalty structure, so a low-penalty corporate filing with long prep still surfaces instead of hiding behind small rupee amounts.

## Key findings (simulated numbers)

- The simulated year holds 104 filings, 11 of them (10.6%) High risk. Probability-weighted expected penalty and interest is INR 45,556, while gross exposure if every filing slipped 15 days is INR 464,570. The gap between those two numbers is exactly why a calendar alone is not a control.
- 92.3% of filings fall due between day 5 and day 20 of the month and that window carries 94.7% of expected cost. TDS payment, professional tax, GST returns, PF and ESI compete with the accounting close for the same finance hours, so prep has to start before the month begins.
- September 2026 is the peak month at 76 prep days and INR 9,158 expected cost, against 18 prep days in a plain monthly-cycle month. Audit completion, tax audit, income tax return and ROC filings stack on top of the monthly cycle in September and October. Planning by filing count understates this because annual items need 14 to 25 prep days each.
- The top risk items are the income tax return (risk score 37.3), advance tax instalments (32.0, expected cost INR 10,144 across 4 instalments) and statutory audit completion (31.5). Starting prep earlier on items needing 5 or more prep days, modelled as a 40% cut in late probability, saves INR 9,920 or 21.8% of expected cost.
- Company Secretary filings are 10 in number with 3 High or Medium risk, yet a backup owner saves only INR 151 of expected penalty in the model. Rupee penalty understates corporate filing risk, because the real cost is diligence findings, director exposure and investor questions.

- Scenario extension (simulated): September annual items need 43 of its 76 prep days; pulling half of that annual prep into July and August moves 21.5 prep days out of September and cuts the peak month to 54.5 prep days.
Full detail is in `findings.md`, with `compliance_calendar_simulated.csv`, `monthly_risk_summary.csv`, `risk_by_obligation.csv`, `risk_by_owner.csv` and `summary.csv` as the computed outputs.

## How I would explain it in an interview

"Most compliance calendars are just a list of due dates. I wanted to turn one into a risk tracker a finance head can act on. On simulated data for an Indian SaaS company, the calendar has 104 filings in a year, but the insight is concentration. Over 92% fall due between day 5 and day 20, right on top of month-end close, and September needs 76 prep days against 18 in a normal month because audit and tax filings stack up. So the control is not more reminders. It is start dates, named owners with backups, and pulling audit prep into July. I also kept two cost views: expected cost to rank where slippage is expensive, and 15-day exposure, which is about ten times larger, to show the stress case. And I would flag that ROC filings look cheap in penalty terms but carry diligence risk, so ranking only by rupees would mislead. With real data, I would replace my assumed late probabilities with actual planned versus filed dates and root causes, and link each filing to its data-ready date, like the sales register freeze for GST."

If asked what I would do in the first month: confirm the obligation list with the company's CA and CS against its actual registrations, load the last 12 months of filing history, and put a 30-day lookahead with owner, backup and data-ready status into the monthly close meeting.

## Skills and keywords shown

Compliance calendar, filing risk, GST and TDS cycle awareness, ROC and audit sequencing, expected cost and exposure modelling, owner and backup controls, Python with pandas and numpy.
