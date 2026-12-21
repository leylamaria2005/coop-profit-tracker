"""Coop profit tracker- INST 326 Final Project
record classes and tracker class
Course concepts used: 
module 4: classes, methods, __init__()
module 5: tuples, dictionary, sets
module 6: sorting, generators, min and max
module 7: inheritance, overriding methods, abstract base class, super()
module 8: regular expressions"""

import re
#reg expressions to track date, cost, and egg records
date_pattern = r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$"
cost_pattern = r"^(\d{4}-\d{2}-\d{2}),\s*([A-Za-z ]+),\s*(\d+(\.\d{1,2})?)$"
egg_pattern = r"^(\d{4}-\d{2}-\d{2}),\s*(\d+),\s*(\d+),\s*(\d+(\.\d{1,2})?)$"

#abstract base class, lists the methods every record needs
class Record:
    """one dated record of either cost or egg production, this is an abstract base class.
    lists the methods every record needs
    attributes:
        date (str): the date of the record in YYYY-MM-DD format"""
    
    def __init__(self, date):
        """sets up a record with a date
        args:
            date (str): the date of the record in YYYY-MM-DD format
        side effects:
            sets the date attribute
        raises: ValueError if the date format is invalid"""
        date= date.strip()
        if re.search(date_pattern, date) is None:
            raise ValueError("Invalid date format. Please use YYYY-MM-DD.")
        self.date = date

    def to_line(self):
        """returns a string representation of the record in a specific format
        returns:
            str: the string representation of the record"""
        raise NotImplementedError("Subclasses must implement this method.")
    
    def describe(self):
        """returns a string description of the record
        returns:
            str: the description of the record"""
        raise NotImplementedError("Subclasses must implement this method.")

 # inheritance, a cost record is a record (mod 7)   
class CostRecord(Record):
    """money thats spent on caring for your flock.
    attributes:
        date (str): the date of the cost record
        category (str): the category of the cost
        amount (float): the amount of money spent"""
    
    def __init__(self, date, category, amount):
        """sets up a cost record with a date, category, and amount
        args:
            date (str): the date of the cost record in YYYY-MM-DD format
            category (str): the category of the cost
            amount (float): the amount of money spent
        side effects:
            sets the date, category, and amount attributes
        raises: ValueError if the amount is negative"""
        #super() runs the date check from record
        super().__init__(date)
        category = category.strip().lower()
        if category == "":
            raise ValueError("Category cannot be empty.")
        if amount < 0:
            raise ValueError("Amount cannot be negative.")
        self.category = category
        self.amount = float(amount)

    def to_line(self):
        """returns the cost record as one line for the csv file.
        returns:
            str: the string representation of the cost record"""
        return f"{self.date}, {self.category}, {self.amount:.2f}"
    
    def describe(self):
        """returns a string description of the cost record
        returns:
            str: the description of the cost record"""
        return f"Cost Record - Date: {self.date}, Category: {self.category}, Amount: ${self.amount:.2f}"

class EggRecord(Record):
    """eggs collected and sold
    attributes:
        date (str): the date of the egg record
        eggs_collected (int): the number of eggs collected
        dozens_sold (int): the number of dozens sold
        price_per_dozen (float): the price per dozen eggs sold
        """
    def __init__(self, date, eggs_collected, dozens_sold, price_per_dozen):
        """sets up an egg record by calling the parent class with super()
        args:
            date (str): the date of the egg record in YYYY-MM-DD format
            eggs_collected (int): the number of eggs collected
            dozens_sold (int): the number of dozens sold
            price_per_dozen (float): the price per dozen eggs sold
        side effects:
                sets the date, eggs_collected, dozens_sold, and price_per_dozen attributes      
        raises: ValueError if eggs_collected or dozens_sold is negative, or if price_per_dozen is negative"""
        super().__init__(date)
        if eggs_collected < 0 or dozens_sold < 0 or price_per_dozen < 0:
            raise ValueError("numbers cant be negative for egg record.")
        #a dozen is 12 eggs so you cant sell more dozens than you have eggs for
        if dozens_sold * 12 > eggs_collected:
            raise ValueError("You cant sell more eggs than you have collected.")
        self.eggs_collected = eggs_collected
        self.dozens_sold = dozens_sold
        self.price_per_dozen = float(price_per_dozen)

    def income(self):
        """returns the money made from this record's sales as a float."""
        return self.dozens_sold * self.price_per_dozen
    
    def to_line(self):
        """returns the egg record as one line for the csv file."""
        return f"{self.date}, {self.eggs_collected}, {self.dozens_sold}, {self.price_per_dozen:.2f}"
    
    def describe(self):
        """returns a string description of the egg record"""
        return f"Egg Record - Date: {self.date}, Eggs Collected: {self.eggs_collected}, Dozens Sold: {self.dozens_sold}, Price per Dozen: ${self.price_per_dozen:.2f}"


def parse_cost_line(line):
    """turns one line from the expenses file into a CostRecord.
    args:
        line (str): one line from the expenses file
    returns:
        CostRecord: the cost record, or None if the line is in the wrong format"""
    match = re.search(cost_pattern, line.strip())
    if match is None:
        return None
    # group 1 is the date, group 2 is the category, group 3 is the amount
    try:
        return CostRecord(match.group(1), match.group(2), float(match.group(3)))
    except ValueError:
        return None    
    
def parse_egg_line(line):
    """turns one line from the egg file into an EggRecord.
    args:
        line (str): one line from the egg file
    returns:
        EggRecord: the egg record, or None if the line is in the wrong format"""
    match = re.search(egg_pattern, line.strip())
    if match is None:
        return None
    try:
        return EggRecord(match.group(1), int(match.group(2)), int(match.group(3)), float(match.group(4)))
    except ValueError:
        return None

# a key function tells min() and max() what to compare
def get_amount(cost):
    """returns the amount of money spent in a cost record, used as key for min() and max() functions"""
    return cost.amount


class CoopTracker:
    """keeps track of all the care costs and egg records.
    attributes:
        costs (list): a list of CostRecord objects
        egg_records (list): a list of EggRecord objects
        categories (set of str): the different cost categories with no repeats"""
    def __init__(self):
        """sets up a empty CoopTracker with empty lists for costs and egg records, and an empty set for categories"""
        self.costs = []
        self.egg_records = []
        self.categories = set()

    def add_cost(self, cost):
        """adds a care cost to the tracker
        args:
            cost (CostRecord): the cost record to add
        side effects:
            adds the cost to the costs list and the category to the categories set
            """
        self.costs.append(cost)
        self.categories.add(cost.category)

    def add_egg_record(self, egg_record):
        """adds an egg record to the tracker
        args:
            egg_record (EggRecord): the egg record to add
        side effects:
            adds the egg record to the egg_records list"""
        self.egg_records.append(egg_record)

# these use generator expressions inside sum()
    def total_costs(self):
        """returns the total amount of money spent on care costs as a float"""
        return sum(cost.amount for cost in self.costs)

    def total_income(self):
        """returns the total income from egg sales as a float"""
        return sum(record.income() for record in self.egg_records)

    def total_eggs(self):
        """returns the total number of eggs collected as an int"""
        return sum(record.eggs_collected for record in self.egg_records)
    def total_dozens_sold(self):
        """returns the total number of dozens sold as an int"""
        return sum(record.dozens_sold for record in self.egg_records)
    
    def profit(self):
        """returns the profit (float). a negative number means a loss"""
        return self.total_income() - self.total_costs()

    def cost_per_dozen(self):
        """returns how much it costs to produce one dozen eggs
        returns:
            float: total costs divided by dozens collected
        raises:
            ValueError: if no eggs were collected"""
        dozens_collected = self.total_eggs() / 12
        if dozens_collected == 0:
            raise ValueError("no eggs were collected")
        return self.total_costs() / dozens_collected

    def break_even_price(self):
        """returns the price per dozen needed to cover all care costs.
        returns:
            float: total costs divided by dozens sold
        raises:
            ValueError: if no dozens were sold"""
        dozens_sold = self.total_dozens_sold()
        if dozens_sold == 0:
            raise ValueError("no eggs were sold")
        return self.total_costs() / dozens_sold

    # dictionary
    def costs_by_category(self):
        """returns a dictionary of the total spent in each category.
        returns:
            dict of str to float: like {"feed": 49.98, "vet": 40.0}"""
        totals = {}
        for cost in self.costs:
            #get() starts at 0 the first time a category shows up
            totals[cost.category] = totals.get(cost.category, 0) + cost.amount
        return totals

    # sorting with a key and reverse=True
    def categories_by_cost(self):
        """returns the category names sorted from most to least money spent.
        returns:
            list of str: category names, biggest total first"""
        totals = self.costs_by_category()
        return sorted(totals, key=totals.get, reverse=True)


    # min() and max() with a key function
    def biggest_cost(self):
        """returns the single biggest care cost.
        returns:
            CostRecord: the cost with the largest amount
        raises:
            ValueError: if there are no costs"""
        if len(self.costs) == 0:
            raise ValueError("There are no costs.")
        return max(self.costs, key=get_amount)

    def smallest_cost(self):
        """returns the single smallest care cost.
        returns:
            CostRecord: the cost with the smallest amount
        raises:
            ValueError: if there are no costs"""
        if len(self.costs) == 0:
            raise ValueError("There are no costs.")
        return min(self.costs, key=get_amount)
    