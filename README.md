# IDX-Exchange-Data-Analyst
Analysis of California residential real estate using CRMLS MLS data from the Trestle API. The project pulls monthly sold and listing records, cleans them, adds 30-year mortgage rates from FRED, engineers market metrics, flags outliers, and presents the results in Tableau dashboards and a market report on Orange County.

**Data:** CRMLS sold and listing records, January 2024 – August 2026 (residential properties only)
**Tools:** Python (pandas, geopandas), Trestle API, FRED, Tableau

## Key findings (Orange County)

Orange County, August 2026 compared with August 2025:

| Metric | Aug 2026 | Change |
|---|---|---|
| Median close price | $1,175,000 | +4.4% |
| Median price per sq ft | $671 | +1.2% |
| Median living area | 1,661 sq ft | +2.2% |
| Close-to-original-list ratio | 98.6% | up from 98.2% |

- Price growth is slowing, and part of it comes from larger homes selling rather than higher prices per square foot.
- Homes have sold below their original asking price since August 2024, so buyers have room to negotiate.
- Days on market is seasonal: homes sell fastest in April–May and slowest in winter, peaking every January.
- New listings outpace closed sales, at about 84 sales for every 100 new listings.
- Coldwell Banker, First Team and Compass are the top three brokerages in both sales volume and units sold.

The full write-up is in **Market Intelligence Report on Orange County**.

## Project structure

```
IDX-Exchange-Data-Analyst/
├── scripts/
│   ├── crmls_sold.py          # Pull monthly sold data from Trestle
│   └── crmls_listed.py        # Pull monthly listing data from Trestle
├── data/                      # Monthly raw files and concat_monthly_files.py
├── filtering_data.py          # Filter combined data to residential properties
├── eda.py                     # Missing values and numeric distributions
├── fetchFredData.py           # Merge 30-year mortgage rates from FRED
├── data_cleaning.py           # Fix types, dates and invalid values
├── feature_engineering.py     # Add market metrics and school districts
├── outlier_data_quality.py    # Flag outliers and data quality issues
├── school_districts.zip       # California school district shapefile
├── market_analysis.twbx       # Tableau market dashboard
├── competitive_analysis.twbx  # Tableau competitive analysis workbook
└── Market Intelligence Report on Orange County.docx
```

## How it works

The scripts run as a pipeline. Each step reads the previous step's CSV and writes a new one, so every stage can be checked on its own.

1. **Extract.** `crmls_sold.py` and `crmls_listed.py` pull one month at a time from Trestle into the `data/` folder (for example, `CRMLSSold202608.csv`).
2. **Combine.** `data/concat_monthly_files.py` joins the monthly files into `All_Months_Sold_Unfiltered.csv` and `All_Months_Listing.csv`.
3. **Filter.** `filtering_data.py` keeps residential properties and writes `All_Months_Sold.csv`. Removed rows are saved to `*_Filtered_Removed.csv` for reference.
4. **Explore.** `eda.py` writes `Missing_Value_Report_*.csv` and `Numeric_Distribution_Summary_*.csv`. It doesn't change the data.
5. **Add mortgage rates.** `fetchFredData.py` merges the monthly 30-year fixed rate onto both datasets (`*_With_Rates.csv`). The listing file is processed in chunks to avoid memory errors.
6. **Clean.** `data_cleaning.py` fixes data types, dates and invalid values (`*_Cleaned.csv`).
7. **Engineer features.** `feature_engineering.py` adds price per sq ft, sale-to-list ratios, days from listing to contract and contract to close, date parts, and school districts via a spatial join (`*_Features.csv`).
8. **Flag outliers.** `outlier_data_quality.py` flags outliers instead of deleting them (`Sold_Flagged.csv`, `Listing_Flagged.csv`). Each field uses a method suited to its distribution:
   - Price, living area and price per sq ft: IQR on log-transformed values
   - Close-to-original-list ratio: 3×IQR
   - Days on market: 1st and 99th percentile cutoffs

## How to run

**1. Install dependencies**

```
pip install pandas geopandas
```

**2. Pull the data**

Set up your Trestle API credentials, then pull each month:

```
python scripts/crmls_sold.py 2026 8
python scripts/crmls_listed.py 2026 8
```

**3. Run the pipeline in order**

```
python data/concat_monthly_files.py
python filtering_data.py
python eda.py
python fetchFredData.py
python data_cleaning.py
python feature_engineering.py
python outlier_data_quality.py
```

**4. Open the dashboards**

Open `market_analysis.twbx` in Tableau and refresh the data sources (**Data → Refresh**) to load the latest `Sold_Flagged.csv` and `Listing_Flagged.csv`.

## Dashboards

### Market analysis (`market_analysis.twbx`)

**1. Housing Market Dashboard.** Tracks prices and activity over time:

- Median close price, price per sq ft and living area, with % change over the selected period
- Close-to-original-list ratio and average days on market
- Closed sales and new listings by month

**2. California Housing Prices & Property Characteristics.** Shows what drives home prices:

- A city table ranked by median close price, living area or price per sq ft (chosen with **Rank Cities By Area**)
- **Price vs Rooms:** median close price by bedroom or bathroom count, excluding counts with fewer than 30 sales
- **Close Price Distribution by Property Subtype:** box plots comparing price ranges across condos, single-family homes, townhouses, duplexes and other subtypes

Pick the period with the **Start Month** and **End Month** controls. The % change compares those two months, so choose the same month a year apart for year-over-year. Filter by county, city, postal code and property sub type. Outliers are excluded by default.

### Competitive analysis (`competitive_analysis.twbx`)

**1. California Real Estate Competitive Analysis.** Shows who leads the market:

- Top listing agents by sales volume and units sold
- Top brokerages by sales volume and units sold

**2. California Housing Market Competitiveness.** Shows where homes sell fastest and above asking:

- **Market Competitiveness by City:** each city plotted by average days on market and average close-to-original-list ratio, with bubble size showing closed sales. Reference lines at 100% of asking and at average days on market split cities into four groups, from hot (fast and above asking) to slow (long and below asking). Cities with fewer than 30 sales are excluded.
- **Above-Asking Sales Rate by City:** share of sales that closed above original list price
- **Top Fastest-Selling Cities:** cities with the lowest average days on market

Filter by month, county, city, postal code and property sub type. Outliers are excluded by default.