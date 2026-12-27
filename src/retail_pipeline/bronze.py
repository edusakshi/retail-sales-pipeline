"""Bronze layer: keep raw data as it arrived, plus load metadata."""
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F


def read_raw(spark: SparkSession, path: str) -> DataFrame:
    # Everything is read as text so that bad values are not silently lost.
    return spark.read.option("header", True).option("inferSchema", False).csv(path)


def add_metadata(df: DataFrame, source: str) -> DataFrame:
    return (df.withColumn("_source_file", F.lit(source))
              .withColumn("_loaded_at", F.current_timestamp()))
