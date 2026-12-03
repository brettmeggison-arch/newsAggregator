from datetime import datetime, timedelta
# Set start and end dates
start_date = datetime(2023, 1, 1)#datetime(2023, 1, 1)
end_date = datetime(2026, 11, 30)
#size of classifier batches
batch_size = 20
#what we wish to evaluate
query = "intitle:AI AND (intitle:earnings OR intitle:revenue OR intitle:stock OR intitle:financials OR intitle:bubble)"