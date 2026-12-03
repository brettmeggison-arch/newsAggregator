import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import config
from datetime import datetime, timedelta

df = pd.read_csv("headlines_with_sentiment.csv")
df['Date'] = pd.to_datetime(df['Date'])
# Aggregate and Plot by Sentiment
# Set Date as index for resampling
df = df.set_index('Date')

# Group by month and stance, then unstack to create separate columns for Bubble, Not Bubble, Neutral
df_monthly = df.groupby([pd.Grouper(freq='ME'), 'sentiment']).size().unstack(fill_value=0)

# Plotting
plt.figure(figsize=(14, 7))

# Define colors for clarity
colors = colors = {'positive': 'green', 'negative': 'red', 'neutral': 'gray', 'Error': 'orange'}
available_stances = [col for col in df_monthly.columns if col in colors]

for stance in available_stances:
    plt.plot(df_monthly.index, df_monthly[stance], marker='o', linestyle='-', color=colors[stance], label=stance)

plt.title(f"Monthly News Volume: AI Financials Sentiment ({config.start_date} - {config.end_date})", fontsize=14)
plt.ylabel('Number of Articles', fontsize=12)
plt.xlabel('Date', fontsize=12)

ax = plt.gca()
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
plt.xticks(rotation=45)
plt.grid(True, linestyle='--', alpha=0.7)
plt.legend(title='Stance')
plt.tight_layout()


plt.savefig("sentiment.png", dpi=300, bbox_inches="tight")

plt.show()