# Run on Databricks Free Edition
1. Push this project to your GitHub.
2. Sign up for Databricks Free Edition.
3. In Workspace, create a Git folder and paste your repository URL.
4. Open `notebooks/01_bronze.py` and run the first code cell.
5. In Catalog, open workspace > retail > raw and upload the three files from `data/raw`.
6. Run the rest of `01_bronze`, then `02_silver`, then `03_gold`.
7. In the SQL editor run `USE workspace.retail;` and then the queries.

Optional: create a Job with the three notebooks as tasks, in order, to schedule the pipeline.
