"""Coop profit tracker - INST 326 Final Project
tests for my coop profit tracker
run it with: python -m pytest test_coop.py
uses module 3: unit tests, an integration test, a system test, assert, pytest, and math.isclose()
these use test_expenses.csv and test_eggs.csv, which have a few bad lines in them on purpose"""

import math
import os

import pytest

from coop import CostRecord, EggRecord, Record, CoopTracker, parse_cost_line, parse_egg_line
from coop_files import cost_header, append_record, load_costs, load_egg_records, make_summary, write_report
from coop_analysis import costs_dataframe, category_totals, cost_stats
from coop_database import save_to_database, costs_by_category_from_database
from coop_web import scrape_first_paragraph


def make_tracker():
    """makes a small tracker with 3 costs and 2 egg records to use in the tests"""
    tracker = CoopTracker()
    tracker.add_cost(CostRecord("2026-11-01", "feed", 20.00))
    tracker.add_cost(CostRecord("2026-11-08", "Feed", 4.00))
    tracker.add_cost(CostRecord("2026-11-15", "bedding", 6.00))
    tracker.add_egg_record(EggRecord("2026-11-07", 36, 2, 5.00))
    tracker.add_egg_record(EggRecord("2026-11-14", 24, 2, 6.00))
    return tracker


# unit tests for the record classes
def test_cost_record():
    """checks that the category gets lowercased and the extra spaces get taken out"""
    cost = CostRecord("2026-11-01", " Feed ", 24.99)
    assert cost.category == "feed"
    assert math.isclose(cost.amount, 24.99)


def test_egg_income():
    """2 dozen at $5 each should be $10"""
    assert math.isclose(EggRecord("2026-11-07", 36, 2, 5.00).income(), 10.00)


def test_record_has_to_be_overridden():
    """Record is my abstract base class so its methods shouldn't work on their own"""
    with pytest.raises(NotImplementedError):
        Record("2026-11-01").describe()


def test_bad_inputs():
    """edge cases: a bad date, a negative cost, and selling more eggs than you have"""
    with pytest.raises(ValueError):
        CostRecord("11/01/2026", "feed", 5)
    with pytest.raises(ValueError):
        CostRecord("2026-11-01", "feed", -5)
    with pytest.raises(ValueError):
        EggRecord("2026-11-07", 12, 2, 5.00)


# unit tests for the tracker
def test_totals_and_profit():
    """costs are $30 and egg income is $22, so it should be an $8 loss"""
    tracker = make_tracker()
    assert math.isclose(tracker.total_costs(), 30.00)
    assert math.isclose(tracker.total_income(), 22.00)
    assert math.isclose(tracker.profit(), -8.00)


def test_cost_per_dozen_and_break_even():
    """60 eggs is 5 dozen so $30 / 5 = $6, and 4 dozen sold so $30 / 4 = $7.50"""
    tracker = make_tracker()
    assert math.isclose(tracker.cost_per_dozen(), 6.00)
    assert math.isclose(tracker.break_even_price(), 7.50)
def test_no_eggs_yet():
    """edge case: an empty tracker can't divide by zero so it should raise a ValueError"""
    with pytest.raises(ValueError):
        CoopTracker().break_even_price()

def test_categories():
    """feed shows up twice but the set should only keep it once, and feed costs the most"""
    tracker = make_tracker()
    assert tracker.categories == {"feed", "bedding"}
    assert tracker.categories_by_cost() == ["feed", "bedding"]


def test_biggest_and_smallest_cost():
    """max() and min() should find the $20 and the $4 costs"""
    tracker = make_tracker()
    assert math.isclose(tracker.biggest_cost().amount, 20.00)
    assert math.isclose(tracker.smallest_cost().amount, 4.00)


# unit tests for regex, files, pandas, the database, and scraping
def test_regex():
    """a good line turns into a record and bad lines give back None"""
    assert parse_cost_line("2026-11-02,feed,24.99").category == "feed"
    assert parse_cost_line("oops this line is wrong") is None
    assert parse_egg_line("2026-11-30,lots,2,6.00") is None


def test_loading_files():
    """each test file has 1 bad line that should get skipped"""
    tracker = CoopTracker()
    assert load_costs(tracker, "test_expenses.csv") == 1
    assert load_egg_records(tracker, "test_eggs.csv") == 1
    assert len(tracker.costs) == 3


def test_missing_file():
    """edge case: a file that doesn't exist should raise FileNotFoundError"""
    with pytest.raises(FileNotFoundError):
        load_costs(CoopTracker(), "not_a_real_file.csv")


def test_pandas():
    """groupby should add up feed to $24 and describe() should count 3 costs"""
    df = costs_dataframe(make_tracker())
    assert math.isclose(category_totals(df)["feed"], 24.00)
    assert cost_stats(df)["count"] == 3


def test_database():
    """saves to a test database then reads the totals back out"""
    save_to_database(make_tracker(), "test_coop.db")
    rows = costs_by_category_from_database("test_coop.db")
    os.remove("test_coop.db")
    assert rows[0][0] == "feed"


def test_scraping():
    """uses made up html so it doesn't need the internet, and it should skip the empty paragraph"""
    html = "<p> </p><p>The Silkie is a fluffy chicken.</p>"
    assert scrape_first_paragraph(html) == "The Silkie is a fluffy chicken."
    assert scrape_first_paragraph("<div>nothing here</div>") == ""


# integration test: loading the files and making the summary together
def test_files_to_summary():
    """loads both test files and checks the summary matches what I worked out by hand"""
    tracker = CoopTracker()
    load_costs(tracker, "test_expenses.csv")
    load_egg_records(tracker, "test_eggs.csv")
    lines = make_summary(tracker)
    assert "Care costs: $30.00" in lines
    assert "Loss: $8.00" in lines
    assert "Break-even price per dozen: $7.50" in lines


# system test: going through the whole program start to finish
def test_whole_program():
    """loads the files, adds a new cost, saves it, then makes the report and database"""
    # copying the test file first so the real one doesn't get changed
    with open("test_expenses.csv", "r", encoding="utf-8") as file:
        text = file.read()
    with open("system_expenses.csv", "w", encoding="utf-8") as file:
        file.write(text)

    tracker = CoopTracker()
    load_costs(tracker, "system_expenses.csv")
    load_egg_records(tracker, "test_eggs.csv")

    new_cost = CostRecord("2026-12-01", "supplies", 10.00)
    tracker.add_cost(new_cost)
    append_record(new_cost, "system_expenses.csv", cost_header)
    write_report(make_summary(tracker), "system_report.txt")
    save_to_database(tracker, "system_coop.db")

    # loading the file again should find the new cost too
    reloaded = CoopTracker()
    load_costs(reloaded, "system_expenses.csv")
    report_saved = os.path.exists("system_report.txt")

    # cleaning up the files the test made
    os.remove("system_expenses.csv")
    os.remove("system_report.txt")
    os.remove("system_coop.db")

    assert len(reloaded.costs) == 4
    assert report_saved