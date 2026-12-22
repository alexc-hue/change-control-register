"""Regression tests for bugs fixed in commits 5e148b6 and 0bda9ab, and in 1.2.2 and 1.3.0.

Each test was confirmed to fail with its fix temporarily reverted (or, for
1.2.2 and 1.3.0, before the fix was written) before being committed.
"""

from __future__ import annotations

import pandas as pd
import pytest

import change_control
from src.formatting import money
from src.metrics import (
    add_cycle_and_aging,
    cumulative_impact,
    data_notes,
    load_change_log,
    summary_stats,
)

STATUS_DATE = "2026-02-01"


def _changes(statuses, decided_dates):
    n = len(statuses)
    return pd.DataFrame({
        "change_id": [f"C{i}" for i in range(1, n + 1)],
        "date_raised": pd.to_datetime(["2026-01-01"] * n),
        "date_decided": pd.to_datetime(decided_dates),
        "status": statuses,
        "cost_impact": [1000] * n,
        "schedule_impact_days": [1] * n,
        "category": ["Scope"] * n,
        "description": ["test"] * n,
    })


# --- 5e148b6 -----------------------------------------------------------------

def test_cancelled_change_without_decision_date_is_not_counted_as_decided():
    """"Decided" means a decision date exists, not "status isn't Pending".
    A Cancelled change with no date must stay out of the approval-rate
    denominator."""
    changes = add_cycle_and_aging(
        _changes(["Approved", "Rejected", "Cancelled"], ["2026-01-05", "2026-01-10", None]),
        STATUS_DATE,
    )
    stats = summary_stats(changes)
    assert stats["approval_rate_pct"] == pytest.approx(50.0)


def test_negative_money_puts_the_sign_before_the_symbol():
    assert money(-9000) == "-$9,000"
    assert money(9000) == "$9,000"


def test_timing_str_falls_back_when_cycle_days_is_missing():
    row = {"status": "Approved", "cycle_days": pd.NA, "days_open": pd.NA, "is_stale": False}
    assert change_control.timing_str(row) == "decided in N/A"


# --- 0bda9ab -----------------------------------------------------------------

def test_markdown_report_says_n_a_when_nothing_is_decided(monkeypatch, tmp_path):
    """With no decided changes the approval rate is None; the markdown report
    has to print 'n/a', not the string 'None'."""
    changes = add_cycle_and_aging(_changes(["Pending", "Pending"], [None, None]), STATUS_DATE)
    stats = summary_stats(changes)
    assert stats["approval_rate_pct"] is None

    monkeypatch.setattr(change_control, "ASSETS_DIR", str(tmp_path))
    change_control.write_report_markdown(changes, stats, [])
    report = (tmp_path / "report.md").read_text(encoding="utf-8")

    assert "**Approval rate:** n/a%" in report
    assert "None" not in report


def test_free_text_cannot_break_the_markdown_table():
    assert change_control._escape_md_cell("a|b\nc") == r"a\|b c"
    assert change_control._escape_md_cell(float("nan")) == ""


# --- 1.2.2 -------------------------------------------------------------------

def test_status_matching_ignores_case_and_whitespace():
    """"pending" or " Approved" used to vanish from every count with no warning."""
    changes = add_cycle_and_aging(
        _changes(["pending", " Approved", "REJECTED ", "Pending"], [None, "2026-01-05", "2026-01-10", None]),
        "2026-03-01",
    )
    stats = summary_stats(changes)
    assert (stats["pending_count"], stats["approved_count"], stats["rejected_count"]) == (2, 1, 1)
    assert stats["stale_pending_count"] == 2
    assert list(changes["status"]) == ["Pending", "Approved", "Rejected", "Pending"]
    assert list(cumulative_impact(changes)["change_id"]) == ["C2"]


def test_load_change_log_tidies_status(tmp_path):
    path = tmp_path / "log.csv"
    path.write_text(
        "change_id,date_raised,date_decided,status,cost_impact,schedule_impact_days\n"
        "C1,2026-01-01,,  pending ,100,1\n"
        "C2,2026-01-02,2026-01-04,approved,200,2\n"
        "C3,2026-01-03,,On Hold,300,3\n",
        encoding="utf-8",
    )
    assert list(load_change_log(str(path))["status"]) == ["Pending", "Approved", "On Hold"]


def test_cycle_and_aging_columns_are_numeric_not_object():
    """pd.NA made these object columns, so comparisons and sums went through slow
    object paths that depend on pandas' NA rules."""
    changes = add_cycle_and_aging(_changes(["Approved", "Pending"], ["2026-01-05", None]), STATUS_DATE)
    assert changes["cycle_days"].dtype == "float64"
    assert changes["days_open"].dtype == "float64"
    assert changes["is_stale"].dtype == bool


def test_money_does_not_print_minus_zero():
    assert money(-0.4) == "$0"
    assert money(-0.6) == "-$1"
    assert money(0.4) == "$0"


# --- 1.3.0 -------------------------------------------------------------------

HEADER = "change_id,description,category,cost_impact,schedule_impact_days,date_raised,status,date_decided\n"
SAMPLE = ["CC01,Valve spec,Design,12000,5,2026-01-20,Approved,2026-01-28",
          "CC02,Standby claim,Commercial,19000,3,2026-05-02,Pending,"]


def _run(monkeypatch, tmp_path, capsys, *rows, sample=SAMPLE):
    """change_control.py end to end on a small log, as of 2026-08-01: (console output, report.md)."""
    (tmp_path / "change_log.csv").write_text(HEADER + "\n".join([*sample, *rows]) + "\n", encoding="utf-8")
    monkeypatch.setattr(change_control, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(change_control, "ASSETS_DIR", str(tmp_path))
    change_control.main()
    return capsys.readouterr().out, (tmp_path / "report.md").read_text(encoding="utf-8")


def test_a_change_raised_after_the_status_date_is_left_out(monkeypatch, tmp_path, capsys):
    """A change raised and approved in September counted in the 1 August
    totals, and a pending one printed as open -70 days."""
    out, report = _run(
        monkeypatch, tmp_path, capsys,
        "CC03,Later,Scope,100000,20,2026-09-01,Approved,2026-09-10",
        "CC04,Later still,Scope,100000,20,2026-10-10,Pending,",
    )
    note = "2 change(s) raised after the status date, left out (CC03, CC04)"
    for text in (out, report):
        assert note in text
        assert "$12,000" in text and "100,000" not in text
        assert "open -" not in text
    assert "Total changes logged: 2  (Approved 1, Rejected 0, Pending 1)" in out


def test_a_change_decided_after_the_status_date_is_still_pending(monkeypatch, tmp_path, capsys):
    out, _ = _run(monkeypatch, tmp_path, capsys, "CC03,Decided later,Scope,7000,2,2026-07-20,Approved,2026-08-10")
    assert "1 change(s) decided after the status date, counted as pending (CC03)" in out
    assert "(Approved 1, Rejected 0, Pending 2)" in out
    assert "Pending cost exposure:    $26,000" in out
    assert "(Scope, Pending)  open 12d  Decided later" in out


def test_a_change_dated_on_the_status_date_counts():
    log = _changes(["Approved"], ["2026-02-01"])
    assert summary_stats(add_cycle_and_aging(log, STATUS_DATE))["approved_count"] == 1
    assert data_notes(log, STATUS_DATE) == []


@pytest.mark.parametrize("row, note", [
    ("CC03,x,Scope,7000,,2026-07-01,Approved,2026-07-05",
     "1 change(s) with no schedule impact recorded, counted as 0 days (CC03)"),
    ("CC03,x,Scope,,2,2026-07-01,Approved,2026-07-05", "1 change(s) with no cost impact recorded, counted as $0 (CC03)"),
    ("CC03,x,Scope,7000,2,,Pending,", "1 change(s) pending with no raised date, so days open are unknown (CC03)"),
    ("CC03,x,Scope,7000,2,2026-07-01,,",
     "1 change(s) with a status other than Pending, Approved or Rejected, not in those totals (CC03)"),
    ("CC03,x,Scope,7000,2,2026-07-01,Aproved,2026-07-05",
     "1 change(s) with a status other than Pending, Approved or Rejected, not in those totals (CC03)"),
    (",x,Scope,7000,,2026-07-01,Pending,", "1 change(s) with no schedule impact recorded, counted as 0 days ((no id))"),
])
def test_a_blank_cell_is_reported_and_does_not_stop_the_run(monkeypatch, tmp_path, capsys, row, note):
    out, report = _run(monkeypatch, tmp_path, capsys, row)
    assert f"Data quality: {note}" in out
    assert f"**Data quality:** {note}" in report
    assert "nan" not in out.lower() and "nan" not in report.lower()


def test_running_totals_carry_on_past_a_blank_impact():
    log = _changes(["Approved"] * 3, ["2026-01-05", "2026-01-06", "2026-01-07"])
    log["schedule_impact_days"] = [2, float("nan"), 3]
    assert list(cumulative_impact(log)["cum_schedule_days"]) == [2, 2, 5]


def test_numeric_change_ids_work(monkeypatch, tmp_path, capsys):
    out, _ = _run(monkeypatch, tmp_path, capsys, sample=[row.replace("CC0", "") for row in SAMPLE])
    assert "  1        $12,000" in out


def test_schedule_days_are_labelled_as_a_sum(monkeypatch, tmp_path, capsys):
    """+38 days in the sample is a sum of estimates. Changes that overlap or use
    up float don't move the finish by that much."""
    out, report = _run(monkeypatch, tmp_path, capsys)
    label = "a sum of individual estimates, not a time impact analysis"
    assert label in out and label in report


def test_report_md_has_the_same_line_endings_on_every_system(monkeypatch, tmp_path, capsys):
    _run(monkeypatch, tmp_path, capsys)
    assert b"\r" not in (tmp_path / "report.md").read_bytes()
