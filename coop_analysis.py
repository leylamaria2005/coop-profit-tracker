"""Coop profit tracker - INST 326 Final Project
data analysis with pandas
Course concepts used:
module 10: pandas, data visualizations, statistics"""
import pandas as pd   # type: ignore

def costs_dataframe(tracker):
    """puts the trackers costs into a pandas dataframe
    args:
        tracker (CoopTracker): the tracker to get costs from
    returns:
        dataframe: columns: date, category, amount"""
    rows = []
    for cost in tracker.costs:
        rows.append([cost.date, cost.category, cost.amount])
    return pd.DataFrame(rows, columns=["date", "category", "amount"])

def category_totals(df):
    """ gets the total costs by category with groupby, largest first
    args:df (dataframe): the costs dataframe
    returns:
        series: category names and their totals"""
    return df.groupby("category")["amount"].sum().sort_values(ascending=False)

def cost_stats(df):
    """gets basic statistics about the costs
    args:
        df (dataframe): the costs dataframe
    returns:
        series: count, mean, std, min, quartiles, and max"""
    return df["amount"].describe()

def save_cost_chart(df, path):
    """saveds a bar graph of spending by category using pandas plot method
    args:
        df (dataframe): the costs dataframe
        path (str): the file to save the chart to
    side effects:
        creates or overwrites a file at path"""
    totals = category_totals(df)
    chart = totals.plot(kind="bar", color="goldenrod", title="Care Costs by Category")
    chart.set_xlabel("Category")
    chart.set_ylabel("Amount spent ($)")
    chart.figure.tight_layout()
    chart.figure.savefig(path)