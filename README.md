# Change Control Register

![CI](https://github.com/alexc-hue/change-control-register/actions/workflows/tests.yml/badge.svg) [![codecov](https://codecov.io/gh/alexc-hue/change-control-register/graph/badge.svg)](https://codecov.io/gh/alexc-hue/change-control-register) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) ![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)

Operationalizes change control as an ongoing process, not a point-in-time
list. Tracks a project's change log over time and answers what a single
snapshot can't: how much has the budget actually crept as changes get
approved, how long decisions are taking, and which pending changes have been
sitting undecided too long.

The project-controls toolkit is six tools:
[project-controls-dashboard](https://github.com/alexc-hue/project-controls-dashboard),
[schedule-health-analyzer](https://github.com/alexc-hue/schedule-health-analyzer),
**change-control-register** (this repo),
[risk-trend-tracker](https://github.com/alexc-hue/risk-trend-tracker),
[project-controls-reporting-engine](https://github.com/alexc-hue/project-controls-reporting-engine),
[recovery-scenario-planner](https://github.com/alexc-hue/recovery-scenario-planner).
A separate practice model applies the same methods to data center
delivery, on synthetic data:
[commissioning-readiness-gate](https://github.com/alexc-hue/commissioning-readiness-gate).

![Cumulative cost](assets/cumulative_cost.png)

## Problem

A change register usually gets reviewed as a point-in-time list: here are
the open changes, here's their cost impact, done. That misses the two
things that actually matter for change control as a process: is the
approved baseline quietly drifting upward change by change (budget creep),
and is the decision process itself healthy, or are changes sitting in
limbo for months while cost and schedule exposure sits unresolved.

## Approach

- Track every change with its raised date, decision date (if decided), cost
  and schedule impact, and status (Approved / Rejected / Pending). This is
  the log side of what the PMBOK Guide calls the Perform Integrated Change
  Control process.
- Report the log as it stood on the status date. A change raised later is
  left out, and one decided later still counts as pending. The report names
  both, and any change where a blank cell affects a figure.
- For decided changes, compute the decision cycle time (days from raised to
  decided). For pending ones, compute days open against a status date, and
  flag anything open longer than a stale threshold (30 days by default).
- Order approved changes by decision date and run a cumulative sum, cost and
  schedule impact separately, to show the actual shape of budget/schedule
  creep over the project's life rather than a single end total.
- Report approval rate and average cycle time as process-health indicators.

Deliberately not scored into a single 0-100 number the way the schedule
health tool is: approved change cost isn't inherently bad, a lot of it is
legitimate client-driven scope growth, so collapsing cost/schedule impact
into a good/bad score would misrepresent what the data means. This tool
reports clear descriptive metrics and flags instead.

The sample data is a fictional 14-change log on a compressor station
upgrade over about six months, with a mix of fast and slow approvals, two
rejected changes, and two changes still pending, both of them stale.

## Implementation

Built in Python so change-log tracking doesn't depend on a spreadsheet
formula surviving the next edit: pandas for the cycle-time and
cumulative-sum logic, matplotlib for the charts.

## Result

```
CHANGE CONTROL REPORT
================================================================
Total changes logged: 14  (Approved 10, Rejected 2, Pending 2)
Approval rate (of decided changes): 83.3%
Average decision cycle time: 14.9 days
Stale pending changes (open > 30d): 2

Approved cost impact:     $139,000
Approved schedule impact: +38 days
Pending cost exposure:    $48,000
Pending schedule exposure: +9 days
Schedule days are a sum of individual estimates, not a time impact analysis.
```

This block is checked in CI against what the script actually prints (see `tests/test_readme_result.py`), so it can't quietly fall out of date.

A saved copy of this report, including the full change log, is generated
alongside the charts: see [assets/report.md](assets/report.md).

## Screenshots

**Budget creep:** cumulative approved cost impact, in the order changes
were decided.

![Cumulative cost](assets/cumulative_cost.png)

**Decision cycle time:** days to decide for resolved changes (green), days
open for pending ones (amber, red if stale).

![Cycle time](assets/cycle_time.png)

## What I learned

The interesting number here isn't the total change impact, it's the shape
of the cumulative curve: a project where changes trickle in steadily reads
very differently to a sponsor than one where the same total cost impact
arrived in two large jumps late in the project. Keeping the cost/schedule
creep and the process-health metrics (cycle time, staleness) as separate,
plainly-labeled outputs rather than merging them into one score was the
right call here, a slow approval process and a large budget increase are
two different problems with two different owners, and conflating them
would make the report less actionable, not more.

## Limitations

- No workflow/approval-chain modeling (who approved it, at what authority
  level), just raised/decided dates and a final status.
- The schedule impact is a plain sum of each change's own estimate. Changes
  that overlap, or that only use up float, don't move the finish date by
  their sum, so +38 days is not a forecast. That takes a time impact
  analysis on the schedule itself.
- Cumulative impact is ordered by decision date, not by when the underlying
  cost was actually incurred, appropriate for tracking baseline drift, not
  a substitute for actual cost-to-date reporting.
- The approve/reject decision itself is a given input, not something the
  tool evaluates or recommends, that authority stays with whoever the
  client's governance structure assigns it to. Meant to sit alongside a
  contract/commercial management system as the log, not replace it.
- Size-tested with `benchmarks/size_test.py` on a 2018 laptop (Intel
  i7-8750H, Python 3.14), single runs, so treat the numbers as a guide:
  1,000 changes run end to end in about 2 seconds, 10,000 in about 4 and
  100,000 in under 30. The cycle-time chart shows the 30 changes that waited
  longest; the console report and report.md list every change.

## Run it

```bash
pip install -r requirements.txt
python change_control.py
```

Swap in your own `data/change_log.csv` (same columns) to point it at a real
change register. The `STATUS_DATE` constant near the top of
`change_control.py` is this fictional register's own reporting cutoff too,
not read from the CSV, so update it by hand as well.

To see how it copes with bigger generated change logs, run `python
benchmarks/size_test.py`. It prints run time and peak memory at each size.
It's a hand-run check, not part of the test suite; measured numbers are
under Limitations.
