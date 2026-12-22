# Changelog

All notable changes to this project are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and version numbers
follow [Semantic Versioning](https://semver.org/).

## [1.3.0] - 2026-12-23

No figure changed on the sample data. A log with dates after the status date will give different
totals.

### Fixed

- Changes dated after the status date counted in the report. One raised and approved in September was
  part of the 1 August totals, and a pending one read "open -70d". A change raised later is now left
  out, one decided later counts as pending, and the report names both.
- A blank schedule impact, status or change ID, or a pending change with no raised date, stopped the
  run. The run now finishes, and the report names every change whose blank affects a figure.
- A blank cost was counted as $0 without saying so, and showed as "$nan" in the log. The report now
  names it.
- Change IDs that are plain numbers stopped the run.
- `assets/report.md` is written with the same line endings on every system, so running the tool on
  Windows no longer changes the file.
- The README called Integrated Change Control a PMI process area. It is a process in the PMBOK Guide.

### Changed

- Schedule days are labelled as a sum of individual estimates, not a time impact analysis, in both
  reports, on the chart and in the README.
- The report names changes with a status other than Pending, Approved or Rejected. They were already
  left out of those totals.
- `add_cycle_and_aging` returns the log as of the status date. `as_of` and `data_notes` are new.

## [1.2.4] - 2026-12-22

Documentation release: README only. No code or output changed.

### Changed

- The README lists one data center practice model, since the second is now archived.

## [1.2.3] - 2026-12-10

Documentation release: comments and docstrings only. The code's behaviour and every output are
unchanged.

### Changed

- The 30-day stale threshold is labelled as an assumption; removed a comment that repeated
  `_is_decided()`'s docstring.
- `apply_chrome()`'s docstring no longer says it sets gridlines, and the `chart_style.py` header no
  longer gives an out-of-date repo count. The chart core test pins the new fingerprint.
- Tidied punctuation in comments and docstrings.

## [1.2.2] - 2026-11-23

Bug-fix release. The console report, `assets/report.md` and the charts are unchanged on the sample
data.

### Fixed

- Status matching ignores case and surrounding whitespace. A hand-typed "pending" or " Approved"
  used to drop out of every count (pending, stale, approved, cumulative impact) without a warning.
  `load_change_log` and `add_cycle_and_aging` now write Pending, Approved and Rejected in their
  usual form; any other status is only trimmed.
- `cycle_days` and `days_open` are float columns (NaN where there is no value) instead of object
  columns filled with `pd.NA`.
- `money()` printed a small negative amount such as -0.4 as `-$0`. It now prints `$0`.
- A docstring in `src/metrics.py` used a long dash; it now uses plain punctuation like the rest of
  the repo.

### Added

- Tests for each fix above.

## [1.2.1] - 2026-11-12

Maintenance release. The tool's output is unchanged.

### Changed

- `pytest>=9.0.3` in `requirements-dev.txt` (was `>=7.0`).
- CI runs the tests on Python 3.11, 3.12, 3.13 and 3.14 (was 3.11 and 3.12).
- CI actions are updated (checkout v7.0.1, setup-python v7.1.0, codecov-action v7.1.1) and pinned
  to commit SHAs, not tags.
- README: the list of related repos is the same in all eight repos now. It names the six toolkit
  tools, then the two data center practice models separately.
- README: long dashes replaced with plain punctuation.
- `.gitignore` also covers `.env` files, ruff and coverage caches, build output and editor folders.

## [1.2.0] - 2026-09-28

Performance at larger sizes. Output is unchanged: the console report and report.md are byte-identical to the previous release on the sample data and on generated inputs, and every chart renders pixel-identical on the sample data, so no committed image changed. The only visible difference is on inputs larger than a chart's cap, where the chart now shows a subset and says so in its title.

### Added

- `benchmarks/size_test.py`, a hand-run size test: generates bigger inputs, runs the tool end to end
  and prints run time and peak memory. Not part of CI or the test suite.
- Measured size-test numbers in the README's Limitations section.
- Tests for the chart cap.

### Changed

- The cycle-time chart shows at most the 30 changes that waited longest, built in one pass. 10,000
  changes went from about 12 minutes to about 4 seconds.

## [1.1.0] - 2026-09-28

Checks and tests only. The tool's output is unchanged.

### Added

- A test that runs `change_control.py` end to end on the sample data and checks the README's Result block against what it actually prints, so the README can't drift from the code.
- A check that the committed `assets/report.md` is exactly what the script regenerates.
- Regression tests for the code-review fixes already in 1.0.0: a Cancelled change with no decision date isn't counted as decided, sign-first negative amounts, a missing cycle time shown as N/A, "n/a" rather than "None" in the markdown report, and markdown-safe free text.
- A test that pins the chart colors and styling shared across all six toolkit repos.
- ruff linting, run locally from `ruff.toml` and as its own CI job.
- CI now tests on Python 3.11 and 3.12, matching the "Python 3.11+" badge.
- `.gitattributes` keeps line endings consistent (LF) on every OS.

### Changed

- Removed an unused import in the tests, flagged by the new lint rules.

## [1.0.0] - 2026-09-13

First tagged release, marking the state of the repo before this changelog started. Change log metrics: approval rate, decision cycle time, stale pending changes, and cumulative approved cost and schedule impact, with charts and a markdown report. Includes the fixes from code review, a pytest suite and CI.

[1.2.3]: https://github.com/alexc-hue/change-control-register/compare/v1.2.2...v1.2.3
[1.2.2]: https://github.com/alexc-hue/change-control-register/compare/v1.2.1...v1.2.2
[1.2.1]: https://github.com/alexc-hue/change-control-register/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/alexc-hue/change-control-register/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/alexc-hue/change-control-register/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/alexc-hue/change-control-register/releases/tag/v1.0.0
