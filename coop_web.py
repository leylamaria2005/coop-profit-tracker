"""Coop profit tracker - INST 326 Final Project
getting data from the internet
course concepts used:
module 12: web APIs, HTTP GET requests, the requests module
module 13: web scraping with BeautifulSoup"""

import requests
from bs4 import BeautifulSoup

#this website is government data: avg price of a dozen eggs in U.S cities
egg_price_url = "https://api.bls.gov/publicAPI/v1/timeseries/data/APU0000708111"

# wkipedia asks programs to identify themselves, so I included a user agent header
headers = {"User-Agent": "CoopProfitTracker/1.0 (student class project)"}

# request to get the data from a web API
def get_store_egg_price():
    """gets the latest U.S avg store price for a dozen eggs
    returns: 
           tuple: (price, month, year) as (float, str, str)
    raises: 
    requests.RequestException: if the website can't be reached
        KeyError or IndexError: if the data isn't in the expected format"""
    data = requests.get(egg_price_url, headers=headers).json()
    # the newest price is the first item in the list
    newest_data = data["Results"]["series"][0]["data"][0]
    return float(newest_data["value"]), newest_data["periodName"], newest_data["year"]

# web scraping to get the first paragraph from a wiki page about a chicken breed
# added this to have a concept from module 13
def get_breed_info(breed):
    """gets a chicken breed's Wikipedia page and scrapes its first paragraph.
    args:
        breed (str): the breed name, like "silkie"
    returns:
        str: the first paragraph about the breed, or "" if nothing was found
    raises:
        requests.RequestException: if the page can't be reached"""
    # wiki page names use underscores instead of spaces
    url = "https://en.wikipedia.org/wiki/" + breed.strip().title().replace(" ", "_")
    page = requests.get(url, headers=headers)
    return scrape_first_paragraph(page.text)

def scrape_first_paragraph(html):
    """finds all the paragraph (p) tags and returns the first one that has text
    args:
        html (str): the web page's html
    returns:
        str: the first paragraph's text, or "" if there isn't one"""
    soup = BeautifulSoup(html, "html.parser")
    for paragraph in soup.find_all("p"):
        text = paragraph.text.strip()
        #this is to skip any empty paragraphs on the page
        if text != "":
            return text
    return ""