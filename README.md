# Retail Sales Data Pipeline

A medallion (bronze, silver, gold) pipeline built with PySpark, designed for Databricks and Azure.
The data is **synthetic** and contains deliberate errors.

```
CSV files -> Azure Data Factory -> Data Lake (raw) -> Bronze -> Silver -> Gold (star schema) -> SQL / dashboard
                                                                  |
                                                                  +-> rejected rows with reasons
```

## Star schema
`fact_sales` (one row per order) joins to `dim_customer`, `dim_product` and `dim_date`.

## Data quality
- Silver: removes exact duplicates, trims text, checks types, customers, products, quantity and date.
- Rejected rows are saved with a `reject_reason`.
- Gold: unique order IDs, matching keys and positive sales, otherwise the run fails.

## Run locally
Needs Python 3.10+ and Java 17 (on Windows, WSL is the easiest way).
```
pip install -r requirements.txt
python run_local.py
pytest -v
streamlit run dashboard/app.py
```

## Run in the cloud
See `docs/setup_databricks.md` and `docs/setup_adf.md`.

## Structure
| Folder | Contents |
|---|---|
| `src/retail_pipeline` | Transformation code |
| `notebooks` | Databricks notebooks |
| `sql` | 10 analysis queries |
| `tests` | pytest tests |
| `adf` | Data Factory templates |
| `.github/workflows` | CI: tests and a full run on every push |

## Limitations
- Full reload each run (no incremental loading yet).
- No price history: every order uses the current price.
