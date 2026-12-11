# Workday Year-End & W-2 Readiness: Demo Script

A 25-minute walkthrough to show Workday US Payroll year-end readiness, built around the 2026 W-2 changes.
Generic: run it in a **sandbox or demo tenant** with test workers. Never demo from production or show real employee data.

> Task and report names differ by tenant and release. Search the tenant for "year end", "W-2" and "box" to find the local names before the demo.
> Rules marked **(verify)** come from payroll industry guidance and must be checked against IRS and SSA sources before you present them as fact.

## Audience and goal

| Item | Detail |
|---|---|
| Audience | Delivery leadership, sales (CRO), client payroll and HR leads |
| Goal | Show that we can find and fix year-end problems **before** W-2s are printed, and turn that into a repeatable offer |
| Outcome to ask for | Agreement to run the same health check for clients going through their first or next Workday year-end |

## Prep checklist (day before)

- [ ] Sandbox refreshed recently enough to have the year's pay results.
- [ ] 4 test workers ready (see "Demo personas").
- [ ] Year-end box mapping configuration open in one tab.
- [ ] A pay results / earnings audit report saved with filters for the test workers.
- [ ] One finding prepared in advance to "discover" live (for example, an overtime earning mapped in full instead of the premium only).
- [ ] Screen sharing tested; notifications off; no production tabs open.

## Demo personas

| Persona | Setup | What it shows |
|---|---|---|
| Hourly worker with overtime | Regular + overtime earnings at time-and-a-half | Box 12 code **TT**: only the overtime premium half is qualified |
| Tipped worker | Cash tips reported to the employer | Box 12 code **TP** and the Box 14b tipped occupation code |
| Salaried worker with pre-tax medical | Section 125 medical deduction | Pre-tax deductions reduce Box 1, 3 and 5 wages correctly |
| Worker paid on a holiday | Last December period with a Jan 1 check date | Taxes follow the **check date**, not the period end |

## Agenda

| # | Time | Segment |
|---|---|---|
| 1 | 3 min | Why year-end is different in 2026 |
| 2 | 6 min | Box mapping review |
| 3 | 6 min | Audit the numbers |
| 4 | 4 min | Timing traps: check dates and the 2027 wage base |
| 5 | 3 min | Fix, recalculate, re-audit |
| 6 | 3 min | The offer and next steps |

## 1. Why year-end is different in 2026 (3 min)

Talking points:
- New W-2 reporting for qualified overtime and tips (**verify**):
  - **TT**: qualified overtime compensation, the FLSA premium portion only. For time-and-a-half, that is the extra half, not the full overtime pay.
  - **TP**: cash tips reported to the employer, with a Treasury tipped occupation code in Box 14b.
  - Report the full qualified amount even where the employee's deduction is capped; the cap applies on the employee's return.
- W-2s are due to employees and SSA on **Mon Feb 1, 2027**. There is no automatic extension; a single 30-day extension is possible with Form 8809 (**verify**).
- Errors found after filing mean W-2c corrections, employee confusion and support tickets. Finding them in December is far cheaper.

## 2. Box mapping review (6 min)

Show:
1. Open the year-end box mapping configuration.
2. Walk the standard boxes: Box 1 (federal wages), 3 (Social Security wages), 5 (Medicare wages), 12 codes (C, D, DD, W and others in use), 14.
3. Show where the **TT** and **TP** mappings point.

Checks to call out:
- [ ] TT maps to an earning that holds **only the overtime premium**, not to the full overtime earning.
- [ ] Double-time: only the FLSA-required premium counts as qualified (**verify** the client's policy and pay rules).
- [ ] TP maps to the reported cash tips earning; the tipped occupation code is set for tipped workers.
- [ ] Box 12 DD (employer health coverage cost) is mapped if the employer must report it.
- [ ] No earning or deduction is mapped to two boxes by mistake.

Live "finding": show the pre-planned mapping error and explain the impact (overstated TT on every hourly worker's W-2).

## 3. Audit the numbers (6 min)

Show:
1. Run the pay results or year-to-date earnings audit report for the test workers.
2. Pick the hourly worker: compute the expected TT by hand (overtime hours × half the regular rate) and compare with the YTD amount Workday will report.
3. Pick the salaried worker: show that Box 1 = gross minus pre-tax deductions, and Box 3/5 behave as expected for Section 125.

Talking points:
- **Go-live year caution:** if the client went live mid-year, YTD balances loaded from the previous provider appear in totals but not as Workday pay results. Reconcile the loaded YTD before trusting the W-2 preview.
- Check net pay math before trusting any custom payslip layout; a print layout can show wrong section totals while the calculation is right.

## 4. Timing traps (4 min)

Show the holiday persona:
- A December period paid on **Jan 1, 2027** is 2027 wages because taxes follow the check date. Moving the check date to Dec 31 keeps it in 2026.
- Decide the last 2026 check date **before** the final payroll is calculated.

2027 readiness:
- [ ] Social Security wage base for 2027 is applied before the first January payroll (expected through the Workday tax update; **verify** the SSA figure).
- [ ] Mandatory Roth catch-up for high earners (prior-year FICA wages over the threshold) is configured if the client offers a 401(k) with catch-up (**verify**).
- [ ] New-year benefit deduction amounts are loaded with the correct effective dates.

## 5. Fix, recalculate, re-audit (3 min)

Show:
1. Correct the TT mapping (or the earning setup behind it).
2. Explain the follow-up: for already-paid periods, the mapping change affects year-end reporting; no pay recalculation is needed unless taxes changed.
3. Re-run the audit report and show the corrected TT figure.

Talking point: every fix gets a before/after screenshot and a note in the client's year-end log, so the client can sign off.

## 6. The offer and next steps (3 min)

**First-year Workday HCM & Payroll health check** (fixed scope, 2–3 weeks):
- Year-end box mapping review, including TT/TP and Box 14b.
- YTD reconciliation, especially for go-live-year loads.
- Check-date and holiday calendar review for the last payroll.
- 2027 readiness: wage base, Roth catch-up, new-year deductions.
- Core HCM spot checks: business process approvals, security groups, data quality on worker records.
- Deliverable: findings list with severity, fixes applied or planned, and a sign-off log.

Next steps to agree:
- Which clients get the health check first, and by when (before the last December payroll).
- Who owns pricing (sales lead) and who owns delivery.

## Likely questions

| Question | Short answer |
|---|---|
| "Do we need to recalculate past payrolls?" | Usually no for mapping-only fixes; yes if taxable wages or withholding were wrong. |
| "What if W-2s are already filed?" | Correct with W-2c, not by reissuing; plan the corrections in one batch. |
| "Is the overtime deduction capped?" | The cap applies on the employee's return; the employer still reports the full qualified amount (**verify**). |
| "Can this run every year?" | Yes: the same checklist becomes an annual AMS service before each year-end. |

## After the demo

- [ ] Send the one-page summary and checklist to attendees.
- [ ] Log decisions and owners in the daily note.
- [ ] Turn the "Prep" and "Checks" lists into tasks in the Workday configuration checklist.
