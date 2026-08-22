# sales-data-analyzer

A small Python utility to clean, normalize and report on sales CSV data.

**Overview**
- **Project**: sales-data-analyzer — cleans sales data, normalizes fields, and generates a text report and cleaned CSV.
- **Language**: Python
- **Entry point**: `src/main.py`

**Requirements**
- Install dependencies from `requirements.txt`:

```
pip install -r requirements.txt
```

**Usage**
- Run the main script with a CSV file path (local path or URL):

```
python src/main.py data/sample_data.csv
```

- The script reads the CSV, applies cleaning/normalization steps, then writes:
	- `output/cleaned_data.csv` — the cleaned dataset
	- `output/report.txt` — a plain-text sales report

**Expected input columns**
- The CSV should include (at minimum) these columns: `order_id`, `product`, `quantity`, `unit_price`, `customer_email`, `customer_name`, `order_date`, `country`.

**What the tool does**
- Loads the CSV with pandas and prints a short data summary (missing values and duplicate orders).
- Removes invalid products and out-of-range quantities (keeps 0 < quantity <= 100).
- Drops duplicate or missing `order_id` rows.
- Normalizes and validates customer emails (`src/utils.py`) and records an `email_status` (`valid`/`invalid`/`missing`).
- Fills missing `customer_name` and `country` values and normalizes country names.
- Parses `order_date` to datetimes and drops invalid dates.
- Fixes and fills `unit_price` values based on product mode where possible; removes negative or missing prices.
- Adds a `revenue` column = `quantity * unit_price` and generates summary statistics:
	- `Total Orders` (unique `order_id`), `Total Revenue`, and `Average Order Value` (computed as `Total Revenue / Total Orders`).
	- `Top Products` and `Top Countries` by revenue (top 3 each).
	- `Monthly Revenue` ordered by calendar month (January → December).

**Key files**
- `src/main.py` — main pipeline and report generation.
- `src/utils.py` — helpers: `customer_normalize_email()`, `normalize_country()`, `fix_unit_price()`.
- `requirements.txt` — project dependencies.

**Output**
- `output/report.txt` — human-readable sales report.
- `output/cleaned_data.csv` — cleaned dataset ready for further analysis.

**Next steps / Suggestions**
- Add CLI argument parsing (e.g. `argparse`) for more options.
- Add unit tests for `src/utils.py` and end-to-end tests for the pipeline.
- Add logging and configurable output paths.

**Business Insights (examples the tool provides)**
- **Total Revenue & Average Order Value:** overall revenue and AOV (Total Revenue ÷ Total Orders) to monitor business health.
- **Top Products by Revenue:** the top 3 products driving revenue — useful for inventory and marketing prioritization.
- **Top Countries by Revenue:** the top 3 countries by revenue to guide localization and shipping strategies.
- **Monthly Revenue Trends:** calendar-ordered monthly revenue to identify seasonality and peak months.
- **Data Quality & Email Health:** counts of missing/duplicate records removed and `email_status` breakdown (`valid`/`invalid`/`missing`) to assess customer contactability.

