"""Coop profit tracker - INST 326 Final Project
saving the records to a SQLite database
Course concepts used:
module 11: relational databases, sqlite3, CRUD (create and read)"""

import sqlite3

def save_to_database(tracker, db_path):
    """saves the tracker records to a SQLite database
    args:
        tracker (CoopTracker): the tracker to save
        db_path (str): the path to the database file
    side effects:
        creates or overwrites a database file at db_path"""
    #connects to the databse file
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

# deletes old tables so that the data doesnt get duplicated if the program is run multiple times
    cursor.execute("DROP TABLE IF EXISTS costs")
    cursor.execute("DROP TABLE IF EXISTS egg_records")
    cursor.execute('''CREATE TABLE costs (date TEXT, category TEXT, amount REAL)''')
    cursor.execute('''CREATE TABLE egg_records (date TEXT, eggs_collected INTEGER, dozens_sold INTEGER, price_per_dozen REAL)''')

# makes a list of tuples to insert them all at once into the database
    cost_rows= [(cost.date, cost.category, cost.amount) for cost in tracker.costs]
    cursor.executemany("INSERT INTO costs VALUES (?, ?, ?)", cost_rows)

    egg_rows= [(record.date, record.eggs_collected, record.dozens_sold, record.price_per_dozen) for record in tracker.egg_records]
    cursor.executemany("INSERT INTO egg_records VALUES (?, ?, ?, ?)", egg_rows)

    conn.commit()
    conn.close()

def costs_by_category_from_database(db_path):
    """gets the total costs by category from the database
    args:
        db_path (str): the path to the database file
    returns:
        list of tuples: each tuple contains (category, total_cost) sorted by total_cost descending"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

#adds up the costs for each category and sorts them from highest to lowest
    cursor.execute("SELECT category, SUM(amount) FROM costs GROUP BY category ORDER BY SUM(amount) DESC")
    results = cursor.fetchall()

    conn.close()
    return results
