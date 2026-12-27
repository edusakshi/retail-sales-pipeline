# Azure Data Factory step
Set a budget alert first and delete the resource group when you finish.

1. Create a resource group.
2. Create a storage account with **hierarchical namespace** enabled (Data Lake Storage Gen2).
3. Create two containers: `landing` and `raw`. Upload the three CSV files to `landing`.
4. Create a Data Factory and open Studio.
5. Give the Data Factory's managed identity the role **Storage Blob Data Contributor** on the storage account.
6. In Studio, create a linked service, two datasets and a pipeline matching the JSON files in `adf/`.
   Each dataset and the pipeline has a `{}` code view where you can paste the JSON.
   For the linked service choose Data Lake Storage Gen2 with managed identity.
7. Click **Debug**. The three files should appear in `raw`. Take a screenshot for your README.

The JSON files are templates. They have not been run against a real Azure account, so you may need small fixes.

## Connecting to Databricks
With Free Edition, download the files from `raw` and upload them to the Databricks volume by hand.
Write this honestly in your README and in interviews.
