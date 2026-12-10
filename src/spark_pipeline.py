"""Apache Spark Structured Streaming design for production scale.

This file shows how the demo stream scales to Big Data processing.
It is intentionally separate from the website/demo so the project can be
submitted and run without a Spark cluster.

Production flow:
1. Traffic producers publish JSON events to Kafka topic `traffic-events`.
2. Spark reads the stream, parses the schema, and aggregates congestion
   by road segment over a sliding time window.
3. Aggregated congestion is written to a serving store / API.
4. The route engine reads the latest congestion and recalculates routes.

Run only where PySpark and Kafka are available, for example:
    spark-submit src/spark_pipeline.py
"""

from __future__ import annotations


def main() -> None:
    try:
        from pyspark.sql import SparkSession
        from pyspark.sql.functions import avg, col, from_json, window
        from pyspark.sql.types import (
            DoubleType,
            IntegerType,
            StringType,
            StructField,
            StructType,
            TimestampType,
        )
    except ImportError as exc:
        raise SystemExit(
            "PySpark is not installed in this environment. "
            "Use src/traffic_stream.py for the local demo, or install "
            "pyspark to run the production streaming design."
        ) from exc

    spark = (
        SparkSession.builder.appName("real-time-city-route-planner")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )

    schema = StructType(
        [
            StructField("timestamp", TimestampType(), True),
            StructField("segment", StringType(), True),
            StructField("congestion", DoubleType(), True),
            StructField("estimated_speed_kmh", DoubleType(), True),
            StructField("vehicle_count", IntegerType(), True),
        ]
    )

    raw = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", "localhost:9092")
        .option("subscribe", "traffic-events")
        .option("startingOffsets", "latest")
        .load()
    )

    events = raw.select(
        from_json(col("value").cast("string"), schema).alias("event")
    ).select("event.*")

    congestion_by_segment = (
        events.withWatermark("timestamp", "2 minutes")
        .groupBy(window(col("timestamp"), "5 minutes", "1 minute"), col("segment"))
        .agg(
            avg("congestion").alias("average_congestion"),
            avg("estimated_speed_kmh").alias("average_speed_kmh"),
        )
    )

    query = (
        congestion_by_segment.writeStream.outputMode("update")
        .format("console")
        .option("truncate", "false")
        .start()
    )
    query.awaitTermination()


if __name__ == "__main__":
    main()
