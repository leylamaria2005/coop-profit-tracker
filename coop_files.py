"""Coop profit tracker - INST 326 Final Project
reading and writing files
Course concepts used:
module 1: variables, conditionals, loops, functions
module 2: strings, lists, files
module 4: using a class (Path from pathlib)
module 6: generators"""

from pathlib import Path
from coop import parse_cost_line, parse_egg_line

cost_header= "date,category,amount"
egg_header= "date,eggs_collected,dozens_sold,price_per_dozen"

# this uses generator functions from module 6
def read_lines(path):
    """reads a csv file one line at a time skipping the header
    args:
        path (str): the file to read
    yields:
        tuple: (line_number, line) for each line as (int, str)
    raises:
        FileNotFoundError: if the file doesnt exist
    """
    with open(path, "r", encoding="utf-8") as file:
        line_number= 0
        for line in file:
            line_number= line_number + 1
            line= line.strip()
             #skips the header line at the top
            if line_number == 1 and line.startswith("date"):
                continue
            if line != "":
                yield (line_number, line)

def load_costs(tracker,path):
    """reads the cares costs file and adds eachc cost to the tracker
    args:
        tracker(CoopTracker): the tracker to add costs to
        path (str): the costs csv file
    returns:
        int:how many lines were skipped
    side effects:
        adds costs to the tracker
    raises: 
        FileNotFoundError: if the file doesnt exist
    """
    skipped = 0
    for line_number, line in read_lines(path):
        cost = parse_cost_line(line)
        if cost is None:
            print(f"Warning: skipping line {line_number} in {path}: {line}")
            skipped = skipped + 1
        else:
            tracker.add_cost(cost)
    return skipped


def load_egg_records(tracker, path):
    """reads the egg record file and then adds each record to tracker
    args:
        tracker(CoopTracker): the tracker to add egg records to
        path (str): the egg records csv file
    returns:
        int: how many lines were skipped
    side effects:
        adds egg records to the tracker
    raises:
        FileNotFoundError: if the file doesnt exist
    """
    skipped=0
    for line_number, line in read_lines(path):
        record = parse_egg_line(line)
        if record is None:
            print(f"Warning: skipping line {line_number} in {path}: {line}")
            skipped = skipped + 1
        else:
            tracker.add_egg_record(record)
    return skipped

def append_record(record, path, header):
    """adds a record to the end of a csv file, creating the file if it does not exist
    args:
        record(EggRecord): the record to add
        path(str): the csv file
        header(str): the header to write if the file does not exist
    side effects:
        adds the record to the file, creating the file if it does not exist
    """
    #path is a class and exists() is one of its methods as we learned in mod 4
    is_new_file = not Path(path).exists()
    # "a" means append so it adds to the end of the file instead of erasing it
    with open(path, "a", encoding="utf-8") as file:
        if is_new_file:
            file.write(header + "\n")
        file.write(record.to_line() + "\n")

def make_summary(tracker):
    """crateas a profit/loss summary as a list of lines
    args:
        tracker(CoopTracker): the tracker to summarize
    returns:
        list of str: a list of lines to write to a summary file
    """
    lines = []
    lines.append("=== Coop Profit/Loss Summary ===")
    lines.append(f"Care costs: ${tracker.total_costs():.2f}")
    eggs = tracker.total_eggs()
    lines.append(f"Eggs collected: {eggs} ({eggs / 12:.1f} dozen)")
    lines.append(f"Dozens sold: {tracker.total_dozens_sold()}")
    lines.append(f"Egg income: ${tracker.total_income():.2f}")
    profit = tracker.profit()
    if profit >= 0:
        lines.append(f"Profit: ${profit:.2f}")
    else:
        lines.append(f"Loss: ${-profit:.2f}")
    try:
        lines.append(f"Cost to produce a dozen: ${tracker.cost_per_dozen():.2f}")
    except ValueError as error:
        lines.append(f"Cost to produce a dozen: not available ({error})")
    try:
        lines.append(f"Break-even price per dozen: ${tracker.break_even_price():.2f}")
    except ValueError as error:
        lines.append(f"Break-even price per dozen: not available ({error})")
    return lines

def write_report(lines, path):
    """saves the report lines to a text file.
    args:
        lines (list of str): the report lines
        path (str): where to save the file
    side effects:
        creates or overwrites the file at path"""
    # w replaces the old report each time the program is run, so it always has the latest data
    with open(path, "w", encoding="utf-8") as file:
        for line in lines:
            file.write(line + "\n")