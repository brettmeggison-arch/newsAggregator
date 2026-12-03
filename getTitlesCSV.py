from gnews import GNews
import os
import pandas as pd
from datetime import datetime, timedelta
import time
#custom config.py
import config
import csv

# include separate file for dates with no hits
OUTPUT_CSV = "ai_financials_headlines.csv"
empty_CSV = "empty_dates.csv"

current_date = config.start_date

#start from existing data
completed_windows = set()
output_file_exists = os.path.isfile(OUTPUT_CSV)
if output_file_exists:
    existing_df = pd.read_csv(OUTPUT_CSV)
    completed_windows = pd.to_datetime(existing_df["Date"].unique())
    print(f"Resuming: {len(completed_windows)} dates already saved.")

#keep separate file for dates with no hits
empty_windows = set()
empty_file_exists = os.path.isfile(empty_CSV)
if empty_file_exists:
    existing_empty_df = pd.read_csv(empty_CSV)
    empty_windows = pd.to_datetime(existing_empty_df["Date"].unique())
    print(f"Resuming: {len(completed_windows)} dates already saved.")
else:
    empty_windows = pd.DataFrame(columns=['Date'])

#keep track of any queries going over limit
maxed_out_update=0
maxed_out=[]

print("Starting daily extraction. This will take a while...")

while current_date <= config.end_date:
    next_date = current_date + timedelta(days=1)
    # Query for just ONE day at a time to stay under the 100-result cap
    window_str = current_date.strftime("%Y-%m-%d")

    # Skip date windows already saved in headlines.csv or in empty date list
    if (window_str in completed_windows) or (window_str in empty_windows):
        current_date = next_date
        continue

    google_news = GNews(
        language='en',
        country='US',
        start_date=(current_date.year, current_date.month, current_date.day),
        end_date=(next_date.year, next_date.month, next_date.day),
        max_results=100
    )

    articles = google_news.get_news(config.query)

    missing_flag = True
    all_articles = []
    if articles:
        # if we are here, the article list is not empty, and so the current date should not be appended to the empty_csv file
        missing_flag = False
        # add article headlines to list to be put in dataframe
        for article in articles:
            all_articles.append({
                "Date": current_date,
                "Headline": article.get("title")
            })

    #if the date was missing, append to file
    if missing_flag:
        #include header if file doesn't exist
        with open(empty_CSV, mode="a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if not empty_file_exists:
                writer.writerow(["Date"])
            writer.writerow([current_date.strftime("%Y-%m-%d")])

    batch_df = pd.DataFrame(all_articles)

    #append to file
    batch_df.to_csv(
        OUTPUT_CSV, mode="a", index=False, header=not output_file_exists
    )

    if articles and len(articles) == 100:
        maxed_out.append(current_date.strftime('%Y-%m-%d'))
    #if we hit a maxed out day, print it
    if(len(maxed_out) > maxed_out_update):
        print(f"hit cap on: {current_date.strftime('%Y-%m-%d')}")
        maxed_out_update = len(maxed_out)

    # Print progress every month
    if current_date.day == pd.Timestamp(current_date).days_in_month:
        print(f"Scraped through {current_date.strftime('%b %Y')}...")

    # Pause to prevent Google from blocking your IP
    time.sleep(4)

    # Move to the next day
    current_date += timedelta(days=1)

#print num. of times hit max
print(f"number of capped days: {len(maxed_out)}")

