import pandas as pd

# Step 1 - Fetch mortage data from FRED 
url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US"
mortgage = pd.read_csv(url, parse_dates=['observation_date'])
mortgage.columns = ['date', 'rate_30yr_fixed']

# Step 2 – Resample weekly rates to monthly averages
mortgage['year_month'] = mortgage['date'].dt.to_period('M')
mortgage_monthly = (
    mortgage.groupby('year_month')['rate_30yr_fixed']
    .mean()
    .reset_index()
)

# Step 3 & 4 – Merge in chunks to avoid running out of memory
def add_rates(in_file, out_file, date_col, preview_cols):
    first = True
    total = 0
    nulls = 0
    for chunk in pd.read_csv(in_file, chunksize=100_000, low_memory=False):
        chunk["year_month"] = pd.to_datetime(chunk[date_col], errors="coerce").dt.to_period("M")
        merged = chunk.merge(mortgage_monthly, on="year_month", how="left")

        if first:
            print(merged[preview_cols].head())   # Step 5 preview, first chunk only

        merged.to_csv(out_file, mode="w" if first else "a", header=first, index=False)
        first = False
        total += len(merged)
        nulls += merged["rate_30yr_fixed"].isnull().sum()

    # Step 5 – Validate the merge
    print(f"{out_file}: {total:,} rows written, {nulls:,} rows missing a rate\n")

add_rates("All_Months_Sold.csv", "Sold_With_Rates.csv", "CloseDate",
          ["CloseDate", "year_month", "ClosePrice", "rate_30yr_fixed"])
add_rates("All_Months_Listing.csv", "Listing_With_Rates.csv", "ListingContractDate",
          ["ListingContractDate", "year_month", "ListPrice", "rate_30yr_fixed"])

'''
Expected:
Sold_With_Rates.csv: 480,484 rows written, 0 rows missing a rate
Listing_With_Rates.csv: 630,083 rows written, 0 rows missing a rate
'''
