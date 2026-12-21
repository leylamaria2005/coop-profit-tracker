"""Coop profit tracker - INST 326 Final Project
main program: a menu that helps chicken owners track care costs and egg sales
heres how to run it:
    python main.py expenses.csv eggs.csv
course concepts used in this part:
module 1: variables, conditionals, loops, functions
module 5: sets
module 8: regex (checking what the user types in)
also uses argparse for command line arguments and handles bad user input"""

import argparse
import re
import sys

import requests

from coop import CoopTracker, CostRecord, EggRecord, date_pattern
from coop_files import (cost_header, egg_header, append_record, load_costs,load_egg_records, make_summary, write_report)
from coop_analysis import costs_dataframe, category_totals, cost_stats, save_cost_chart
from coop_database import save_to_database, costs_by_category_from_database
from coop_web import get_store_egg_price, get_breed_info

# these are the files my program makes
report_file = "report.txt"
chart_file = "costs_chart.png"
database_file = "coop.db"

menu = """
Coop Profit Tracker
  1. Add a care cost
  2. Add an egg record
  3. View profit/loss summary
  4. View costs by category
  5. Save a report
  6. Save to a database
  7. Compare to the store egg price
  8. Look up a chicken breed
  9. Quit
  """

# this uses concepts from module 5 where you can only pick from a set of valid choices
valid_choices = {"1", "2", "3", "4", "5", "6", "7", "8", "9"}

# categories can only have letters and spaces
category_pattern = r"^[A-Za-z ]+$"


# asking the user for input
# each of these keeps asking until the user types something valid

def ask_for_choice():
    """asks the user to pick a menu option until they pick a valid one
    returns:
        str: the choice, 1-9
    side effects:
        reads what the user types and prints a message if it's wrong"""
    while True:
        choice = input("enter your choice (1-9): ").strip()
        # checks if the choice is in the set of valid choices
        if choice in valid_choices:
            return choice
        print("Please enter a number from 1 to 9.")


def ask_for_date():
    """asks the user for a date until it's in YYYY-MM-DD format.
    returns:
        str: the date
    side effects:
        reads what the user types and prints a message if it's wrong"""
    while True:
        date = input("Date (YYYY-MM-DD): ").strip()
         # uses the same date pattern from coop.py
        if re.search(date_pattern, date) is not None:
            return date
        print("Please type the date like 2026-11-02.")


def ask_for_category():
    """asks the user for a cost category until it only has letters and spaces.
    returns:
        str: the category in lowercase
    side effects:
        reads what the user types and prints a message if it's wrong"""
    while True:
        category = input("Category (like feed, bedding, supplies): ").strip()
        if re.search(category_pattern, category) is not None:
            return category.lower()
        print("Please use only letters and spaces, like feed or vet visit.")


def ask_for_money(prompt):
    """asks the user for an amount of money until they type a number that isn't negative
    args:
        prompt (str): the question to show the user
    returns:
        float: the amount
    side effects:
        reads what the user types and prints a message if it's wrong"""
    while True:
        answer = input(prompt).strip()
        # float() raises a ValueError if the user types letters
        try:
            amount = float(answer)
        except ValueError:
            print("Please enter a number, like 5 or 4.50.")
            continue
        if amount < 0:
            print("The amount can't be negative. Try again.")
            continue
        return amount


def ask_for_whole_number(prompt):
    """asks the user for a whole number until they type one that isn't negative.
    args:
        prompt (str): the question to show the user
    returns:
        int: the number
    side effects:
        reads what the user types and prints a message if it's wrong"""
    while True:
        answer = input(prompt).strip()
        # int() raises a ValueError if the user types letters or decimals
        try:
            number = int(answer)
        except ValueError:
            print("Please enter a whole number, like 12.")
            continue
        if number < 0:
            print("The number can't be negative. Try again.")
            continue
        return number


# these are all the functions for the menu options I created

def add_care_cost(tracker, costs_file):
    """option 1: asks for a new care cost, then adds it to the tracker and the csv file
    args:
        tracker (CoopTracker): the tracker to add the cost to
        costs_file (str): the costs csv file
    side effects:
        reads what the user types, adds to the tracker, and adds a line to the file"""
    date = ask_for_date()
    category = ask_for_category()
    amount = ask_for_money("Amount: $")
    cost = CostRecord(date, category, amount)
    tracker.add_cost(cost)
    # saves it to the file so it's still there next time
    append_record(cost, costs_file, cost_header)
    print("Saved:", cost.describe())


def add_egg_record(tracker, eggs_file):
    """option 2: asks for a new egg record, then adds it to the tracker and the csv file
    args:
        tracker (CoopTracker): the tracker to add the record to
        eggs_file (str): the eggs csv file
    side effects:
        reads what the user types, adds to the tracker, and adds a line to the file"""
    date = ask_for_date()
    eggs = ask_for_whole_number("Eggs collected: ")
    dozens = ask_for_whole_number("Dozens sold: ")
    price = ask_for_money("Price per dozen: $")
    # egg record raises a ValueError if more eggs were sold than collected
    try:
        record = EggRecord(date, eggs, dozens, price)
    except ValueError as error:
        print("Not saved:", error)
        return
    tracker.add_egg_record(record)
    append_record(record, eggs_file, egg_header)
    print("Saved:", record.describe())


def show_summary(tracker):
    """option 3: prints the profit/loss summary based on costs of materials and income from eggs sold
    args:
        tracker (CoopTracker): the tracker to summarize
    side effects:
        prints to the screen"""
    print()
    for line in make_summary(tracker):
        print(line)


def show_costs_by_category(tracker):
    """option 4: shows the costs by category using pandas and saves a bar graph as a png file    
    args:
        tracker (CoopTracker): the tracker with the costs
    side effects:
        prints to the screen and saves the chart picture"""
    if len(tracker.costs) == 0:
        print("There are no care costs yet. Add one with option 1.")
        return
    df = costs_dataframe(tracker)
    print("\nCosts by category:")
    for category, amount in category_totals(df).items():
        print(f"  {category}: ${amount:.2f}")
    stats = cost_stats(df)
    print(f"Number of costs: {stats['count']:.0f}")
    print(f"Average cost: ${stats['mean']:.2f}")
    print("Biggest cost:", tracker.biggest_cost().describe())
    print("Smallest cost:", tracker.smallest_cost().describe())
    save_cost_chart(df, chart_file)
    print("Chart saved to", chart_file)


def save_report(tracker):
    """option 5: saves the profit/loss summary to a txt file
    args:
        tracker (CoopTracker): the tracker to summarize
    side effects:
        writes the report file and prints a message"""
    write_report(make_summary(tracker), report_file)
    print("Report saved to", report_file)


def save_database(tracker):
    """option 6: saves everything to the database, then reads the totals back out
    args:
        tracker (CoopTracker): the tracker to save
    side effects:
        writes the database file and prints to the screen"""
    save_to_database(tracker, database_file)
    print("\nSaved to", database_file)
    print("Costs by category (from the database):")
    for category, total in costs_by_category_from_database(database_file):
        print(f"  {category}: ${total:.2f}")


def compare_prices(tracker):
    """option 7: compares the user's break even price to the U.S. avg store price
    args:
        tracker (CoopTracker): the tracker with the egg records
    side effects:
        gets data from the internet and prints to the screen"""
    print("\nGetting the latest store egg price...")
    # if there's no internet then it shows a message instead of just crashing
    try:
        store_price, month, year = get_store_egg_price()
    except requests.RequestException:
        print("Couldn't reach the egg price website. Check your internet and try again.")
        return
    except (KeyError, IndexError):
        print("The egg price website sent back data we couldn't read. Try again later.")
        return
    print(f"U.S. average store price ({month} {year}): ${store_price:.2f} per dozen")
    # can't compare if no eggs have been sold yet
    try:
        break_even = tracker.break_even_price()
    except ValueError as error:
        print(f"Can't compare yet because {error}.")
        return
    print(f"Your break-even price: ${break_even:.2f} per dozen")
    if break_even <= store_price:
        print("Good news: you can charge the store price and still cover your costs.")
    else:
        print(f"You'd need to charge ${break_even - store_price:.2f} more than the store to break even.")


def look_up_breed():
    """option 8: asks for a chicken breed and shows the first paragraph from its wiki page
    side effects:
        reads what the user types, gets a web page, and prints to the screen"""
    breed = input("Breed name (like Silkie or Rhode Island Red): ").strip()
    if breed == "":
        print("You didn't type a breed")
        return
    print("Looking up", breed + "...")
    try:
        summary = get_breed_info(breed)
    except requests.RequestException:
        print("Couldn't reach the web page. Check your internet and try again.")
        return
    if summary == "":
        print("No info found for", breed + ". Check the spelling and try again.")
    else:
        print(summary)


# command line arguments and main

def parse_args(arglist):
    """reads the two file names from the command line
    args:
        arglist (list of str): the command line arguments
    returns:
        namespace: the arguments, with costs_file and eggs_file"""
    parser = argparse.ArgumentParser(description="Track your flock's care costs and egg sales.")
    parser.add_argument("costs_file", help="csv file of care costs")
    parser.add_argument("eggs_file", help="csv file of egg records")
    return parser.parse_args(arglist)


def main(arglist):
    """loads the csv files, then keeps showing the menu until the user quits
    args:
        arglist (list of str): the command line arguments
    side effects:
        reads and writes files, prints to the screen, and reads what the user types"""
    args = parse_args(arglist)
    tracker = CoopTracker()
    # if a file doesn't exist yet the program still runs and starts with no records
    # the file gets made the first time the user adds a record
    try:
        load_costs(tracker, args.costs_file)
    except FileNotFoundError:
        print(f"No file called {args.costs_file} yet. It will be made when you add a cost.")
    try:
        load_egg_records(tracker, args.eggs_file)
    except FileNotFoundError:
        print(f"No file called {args.eggs_file} yet. It will be made when you add an egg record.")
    print(f"Loaded {len(tracker.costs)} care costs and {len(tracker.egg_records)} egg records.")

    # keeps showing the menu until the user picks 9
    while True:
        print(menu)
        choice = ask_for_choice()
        if choice == "1":
            add_care_cost(tracker, args.costs_file)
        elif choice == "2":
            add_egg_record(tracker, args.eggs_file)
        elif choice == "3":
            show_summary(tracker)
        elif choice == "4":
            show_costs_by_category(tracker)
        elif choice == "5":
            save_report(tracker)
        elif choice == "6":
            save_database(tracker)
        elif choice == "7":
            compare_prices(tracker)
        elif choice == "8":
            look_up_breed()
        else:
            print("Goodbye")
            break


if __name__ == "__main__":
    main(sys.argv[1:])