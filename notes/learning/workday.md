# Workday

Workday HCM tips and findings. Keep entries generic: no client names or client-specific settings.

## Benefits
- Build order matters: eligibility rules → benefit groups → plan years, providers, coverage types and targets → plans → rates → event rules.
- Coverage tiers must match carrier rate tiers exactly.
- Carrier integration testing (834 / Cloud Connect for Benefits) often takes 6–10 weeks: start early.
- Benefit cost to payroll deduction mapping is one of the most error-prone areas; reconcile it in parallel testing.

## Payroll
- State and local tax registrations are a common go-live blocker; track them by state.
- A January 1 go-live avoids YTD balance loads.
- Agree parallel test pass criteria (e.g. net pay within $0.01) before starting.

## Yearly updates
- IRS limits (HSA, FSA, 401(k)), SUI rates and catch-up rules change each year.

## 2026: mandatory Roth catch-up (SECURE 2.0)
*Added 2026-12-09.*
- From **Jan 1, 2026**, employees aged 50+ whose **prior-year FICA wages were over $150,000** (indexed) must make 401(k) catch-up contributions as **Roth**. Only the tax treatment changes, not the dollar limit.
- Payroll must track prior-year FICA wages (Box 3 / Social Security wages) and route those employees' catch-ups to a Roth deduction automatically.
- If a plan allows catch-ups but has no Roth option, **no one** can make catch-up contributions.
- Reported 2026 limits: $24,500 deferral, $8,000 catch-up, $11,250 super catch-up (ages 60–63). Sources disagree on some figures: confirm with the IRS before configuring.
- Checklist items affected: B-23 (401(k)), P-08 (deductions), P-10 (accumulations).

## Common implementation pain points
*From public articles, Dec 2026. Mostly vendor blogs and case write-ups: treat as pointers, not proof.*

| Pain point | What goes wrong | Checklist items |
|---|---|---|
| Too little testing | Skipped scenario tests led to wrong pay at go-live (City of Seattle, followed by a class action) | P-37, B-41 |
| Pay rules messier than test data | Unions, many pay codes, irregular schedules, time rounding issues not caught | P-11, P-17, P-37 |
| Data migration | Duplicate IDs, inconsistent formats, legacy fields with no destination | B-40, P-33, P-34 |
| Integrations | Payroll and carrier feeds need extra build and test time | B-36, B-37 |
| Weak decision ownership | Payroll rule conflicts between departments left unresolved, project stalls | P-35 (and project governance) |
| Workday release cycle | Twice-yearly releases land mid-project and force rework | Plan test windows around releases |
| Adoption after go-live | Training fades; employees need ongoing support | B-38 |

**Takeaway:** test with real-world messy scenarios (unions, overtime, mid-period changes), not clean sample data, and agree who decides payroll rule conflicts before build starts.

## References
- [Benefits & Payroll configuration checklist](../../workday-checklist/benefits-payroll-checklist.csv)
- Roth catch-up: [Rehmann](https://www.rehmann.com/resource/2026-roth-and-catch-up-contribution-updates-a-compliance-guide/), [Pease Bell](https://www.peasebell.com/insights/secure-2-0-roth-catch-up-2026/), [Grassi](https://www.grassiadvisors.com/blog/important-updates-to-employee-benefit-plans-effective-in-2026/)
- Pain points: [Apty](https://apty.ai/blog/common-workday-implementation-challenges/), [Siit](https://www.siit.io/blog/workday-implementation-issues), [Panorama Consulting](https://www.panorama-consulting.com/the-latest-workday-software-failure/), [The Dickinsonian](https://thedickinsonian.com/news/2026/04/30/workday-implementation-continues-to-cause-problems/)
