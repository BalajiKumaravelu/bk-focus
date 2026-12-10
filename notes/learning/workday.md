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

## References
- [Benefits & Payroll configuration checklist](../../workday-checklist/benefits-payroll-checklist.csv)
