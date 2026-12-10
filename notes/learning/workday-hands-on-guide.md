# Workday Hands-on Practice Guide: Payroll Year-End, Payroll Support & AP

A set of practical exercises covering the work a typical Workday support (AMS) engagement asks for: payroll year-end, W-2s, tax and balance checks, pay run troubleshooting, AP and 1099s.
Do each exercise, keep the evidence, and you have a portfolio that shows you can do the work.

## Ground rules (read first)

| Tenant | What you may do |
|---|---|
| **Sandbox / implementation / training tenant** you're authorized to use | All exercises: create test workers, suppliers, pay runs, payments |
| **Production tenant** | **Read-only only**: run reports, view configuration. Never create test data, pay runs or payments |
| **A client you're not assigned to** | Nothing. Don't access it |

- Use **fake test data**: made-up names, fake SSNs/TINs from the test ranges your tenant allows. Never copy real employee or supplier data.
- **Task names vary by Workday release.** Names below are typical; search for the task in your tenant if one doesn't match.
- Screenshots for evidence: hide worker names, IDs and amounts unless they're fake test data.

## How each exercise is laid out

**Goal** → **Set up** → **Do** → **Check** → **Evidence to keep**

---

## Part 1: Payroll year-end

### 1. Year-end readiness checklist
- **Goal:** know what must be true before the last pay run and W-2s.
- **Do:** write a checklist covering:
  - last pay date of the year and first pay date of next year (check date decides the tax year)
  - open items: pending retro, manual payments, unprocessed adjustments
  - next year's IRS limits loaded (401(k)/457(b), catch-up, HSA, FSA)
  - next year's SUI rates loaded
  - imputed income processed (group term life over $50k)
  - W-2 delivery method and consent for electronic W-2s
- **Check:** each line has an owner and a "how to verify" (which report or screen).
- **Evidence:** the checklist.

### 2. W-2 box mapping
- **Goal:** know which pay accumulations feed each W-2 box.
- **Set up:** find the W-2 / year-end reporting setup and the pay accumulations it uses.
- **Do:** build a table of W-2 box → accumulation → pay components. Focus on Box 1, 3, 5 and Box 12 codes:
  - **D** 401(k) pre-tax · **AA** Roth 401(k)
  - **G** 457(b) pre-tax · **EE** Roth 457(b)
  - **W** HSA (employee + employer) · **DD** employer health coverage cost · **C** group term life over $50k
- **Check:** for one test worker, add up their pay results for the year and compare with what the W-2 would show.
- **Evidence:** the mapping table and one worked example.

### 3. Tax and balance validation
- **Goal:** catch balance problems before W-2s.
- **Do:** for 3 test workers, compare year-to-date balances (gross, federal taxable, Social Security wages, Medicare wages) against the sum of their pay results in the payroll register.
- **Check:** Social Security wages stop at the wage base; Medicare doesn't; pre-tax deductions reduce the right wages (Section 125 reduces Social Security/Medicare wages, 401(k)/457(b) doesn't).
- **Evidence:** a short table of expected vs actual, and an explanation of any difference.

### 4. W-2 correction (W-2c) scenario
- **Goal:** fix a wage error after year-end.
- **Set up:** a test worker with a pay result that has a wrong deduction or taxable amount.
- **Do:** correct it in the right way (adjustment or on-demand payment in the right tax year) and see how the W-2 values change.
- **Check:** before/after values for the affected boxes.
- **Evidence:** a "problem → fix → result" write-up.

### 5. Roth catch-up (2026 SECURE 2.0 rule)
- **Goal:** prove catch-ups for high earners go to Roth.
- **Set up:** a test worker aged 50+ with prior-year Social Security (FICA) wages over the threshold ($150,000, indexed: confirm the current figure), enrolled in 401(k) or 457(b) with a catch-up election.
- **Do:** run a pay calculation and look at the deduction results.
- **Check:** the catch-up amount is in the Roth deduction, not pre-tax; a second test worker under the threshold can still use pre-tax catch-up.
- **Evidence:** both pay results side by side.

## Part 2: Payroll support

### 6. Pay run troubleshooting
- **Goal:** diagnose a wrong paycheck quickly.
- **Set up:** break something on purpose for a test worker: end-date a recurring deduction, change a pay rate with the wrong effective date, or remove a tax election.
- **Do:** run the pay calculation, spot the problem in audit/variance reports, trace the cause, fix it, recalculate.
- **Check:** net pay is correct after the fix.
- **Evidence:** "symptom → where I looked → cause → fix" for each case. Do at least 3 different cases.

### 7. Earnings, deductions and tax setup
- **Goal:** configure and test pay components.
- **Do:** create one earning (e.g. overtime or a shift premium) and one deduction (e.g. a post-tax voluntary deduction). Set taxability and accumulations.
- **Check:** pay a test worker and confirm the amounts, the taxes, and the accumulations they land in.
- **Public-sector extra:** read up on FLSA **7(k)** work periods for law enforcement and fire overtime, and note how your tenant would handle a 28-day period.
- **Evidence:** configuration screenshots and test pay result.

### 8. Off-cycle payments
- **Goal:** handle payments outside the regular run.
- **Do:** an on-demand payment (e.g. a missed bonus), a manual payment (a check written outside Workday), and a reversal of one of them.
- **Check:** balances and the payroll register are right after each step.
- **Evidence:** steps and results.

### 9. Payroll audit report
- **Goal:** build a report a payroll team would use every run.
- **Do:** a custom report: worker, pay period, gross, each tax, each deduction, net, with a prompt for the period. Add a "change vs previous period" column if you can.
- **Evidence:** the report definition and a sample output with test data.

## Part 3: Accounts Payable and 1099s

### 10. Supplier to payment, end to end
- **Goal:** understand the full AP cycle.
- **Do:** create a test supplier → supplier invoice → approval → payment run → settlement.
- **Check:** invoice status changes at each step; the payment appears in settlement.
- **Evidence:** a step list with screenshots.

### 11. 1099 readiness
- **Goal:** make sure 1099 totals are right before filing.
- **Set up:** 3 test suppliers: one 1099-NEC (services), one 1099-MISC (e.g. rent), one not reportable (e.g. a corporation).
- **Do:** set the 1099 settings and TIN on each, pay invoices, run the 1099 report.
- **Check:** only reportable suppliers and payment types show; totals match payments; missing TINs are flagged.
- **Evidence:** the report and your check notes.

### 12. AP approval routing
- **Goal:** change who approves invoices.
- **Do:** in a non-production tenant, add or change an approval step on the supplier invoice business process (e.g. extra approval over a dollar amount).
- **Check:** an invoice above the amount routes to the extra approver; one below doesn't.
- **Evidence:** before/after routing and both test invoices.

### 13. AP report
- **Do:** a custom report of unpaid invoices by supplier with due date and amount.
- **Evidence:** report definition and sample output.

## Part 4: Support and documentation

### 14. Workday Support case
- **Do:** write a support case for one of the problems you created in exercise 6: summary, steps to reproduce, expected vs actual, impact, priority, screenshots.
- **Evidence:** the case write-up (a template you can reuse).

### 15. Year-end runbook
- **Do:** a one-page runbook for year-end payroll, W-2s and 1099s: timeline, steps, reports, who signs off.
- **Evidence:** the runbook.

---

## Suggested order

| Week | Exercises |
|---|---|
| 1 | 1 (checklist), 2 (W-2 mapping), 5 (Roth catch-up), 6 (troubleshooting) |
| 2 | 10 (AP cycle), 11 (1099), 9 (payroll report), 15 (runbook) |
| 3 | 3, 4, 7, 8, 12, 13, 14 |

## Showing your work
Pick 3–4 exercises with the strongest evidence and walk through them in 15 minutes: problem, what you did, result. Working examples are more convincing than slides.

Log each exercise in that day's note (`daily/`) so it flows into the weekly status.
