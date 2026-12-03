import pandas as pd
import torch
from transformers import pipeline
from transformers import AutoTokenizer

#read in titles and dates
df = pd.read_csv("ai_financials_headlines.csv")
headlines_list = df["Headline"].tolist()
tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")

encodings = tokenizer(
    df["Headline"].astype(str).tolist(),
    truncation=False,
    add_special_tokens=True,  # Includes [CLS] and [SEP] tokens
)
# calculate token lengths and flag rows over 512
df["token_count"] = [len(ids) for ids in encodings["input_ids"]]
df["exceeds_limit"] = df["token_count"] > 512

# inspect the results
over_limit = df[df["exceeds_limit"]]
print(f"Total rows: {len(df)}")
print(f"Rows exceeding 512 tokens: {len(over_limit)}")

if not over_limit.empty:
    print(over_limit[["headline", "token_count"]].head())


#initialize finbert
device = 0 if torch.cuda.is_available() else -1
finbert = pipeline(
    task="sentiment-analysis",
    model="ProsusAI/finbert",
    tokenizer="ProsusAI/finbert",
    device=device,
)

results = finbert(headlines_list, batch_size=32, truncation=True, max_length=512)

# append labels and confidence scores to the DataFrame
df["sentiment"] = [res["label"] for res in results]
df["confidence"] = [round(res["score"], 4) for res in results]

# save the updated data to a new CSV
df.to_csv("headlines_with_sentiment.csv", index=False)