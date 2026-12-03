
import pandas as pd
from datetime import datetime, timedelta
import time
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import config

# Load the daily data into Pandas
df = pd.read_csv("ai_financials_headlines.csv")

df['Date'] = pd.to_datetime(df['Date'])

df = df.set_index('Date')

df = df.drop_duplicates('Headline')

# Resample and sum the daily counts into monthly totals, ME=month end
df_monthly = df.resample('ME').count()

# Plotting the timeline
plt.figure(figsize=(12, 6))
plt.plot(df_monthly.index, df_monthly['Headline'], marker='o', linestyle='-', color='b')

plt.title(f"True Monthly News Volume: AI Bubble {config.start_date} - {config.end_date})", fontsize=14)
plt.ylabel('Number of Articles Found', fontsize=12)
plt.xlabel('Date', fontsize=12)

ax = plt.gca()
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
plt.xticks(rotation=45)
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()

plt.savefig("totals.png", dpi=300, bbox_inches="tight")

plt.show()
