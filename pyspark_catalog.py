"""Categorized PySpark learning catalog with copyable, display-only examples."""

from __future__ import annotations

from dataclasses import dataclass


CHECKED_AT = "2026-12-07"


@dataclass(frozen=True)
class Topic:
    topic_id: str
    title: str
    group: str
    concept: str
    use_when: str
    architecture: str
    steps: tuple[str, ...]
    requirements: str
    cautions: str
    example: str
    source: str
    example_language: str = "python"


@dataclass(frozen=True)
class Group:
    group_id: str
    title: str
    summary: str
    topics: tuple[Topic, ...]


def topic(
    topic_id: str,
    title: str,
    group: str,
    concept: str,
    use_when: str,
    architecture: str,
    steps: tuple[str, ...],
    example: str,
    source: str,
    requirements: str = "PySpark with a matching Java runtime; install only when running examples.",
    cautions: str = "Review data size, schema, cost, and environment before production use.",
    language: str = "python",
) -> Topic:
    return Topic(
        topic_id, title, group, concept, use_when, architecture, steps,
        requirements, cautions, example, source, language,
    )


FOUNDATIONS = Group(
    "foundations",
    "PySpark Foundations",
    "Spark ecosystem, sessions, immutable distributed data, schemas, and lazy execution.",
    (
        topic(
            "spark-ecosystem",
            "Spark and the PySpark ecosystem",
            "Foundations",
            "PySpark is Spark's Python API. Core RDD, SQL/DataFrames, Structured Streaming, MLlib, and Spark Connect provide distributed processing surfaces.",
            "Choose Spark when datasets and transformations exceed one-machine or one-process workflows and distributed batch/stream processing is justified.",
            "Python application -> PySpark API -> Spark logical/physical plan -> cluster jobs and tasks.",
            (
                "Estimate data volume, parallelism, latency, and governance needs.",
                "Choose SQL/DataFrame APIs before RDDs.",
                "Choose one managed or self-managed runtime: local, Databricks, EMR, Glue, Synapse, Fabric, Kubernetes, or YARN.",
            ),
            '''ecosystem = {
    "sql": "DataFrame and SQL",
    "streaming": "Structured Streaming",
    "ml": "MLlib pipelines",
    "core": "RDDs and distributed execution",
}
print(ecosystem)''',
            "https://spark.apache.org/docs/latest/api/python/",
            "Python only; this overview snippet does not start Spark.",
            "Spark is not automatically faster for small data. Cluster startup and shuffle may dominate a small job.",
        ),
        topic(
            "spark-session",
            "SparkSession lifecycle",
            "Foundations",
            "SparkSession is the primary Python entry point for DataFrames, SQL, configuration, and catalog access.",
            "Create one session for an application, set application identity, and stop it in a controlled shutdown path.",
            "Python main -> SparkSession -> Spark driver JVM -> cluster runtime.",
            (
                "Use SparkSession.builder to configure the session.",
                "Select local or cluster master from deployment configuration, not hardcoded production credentials.",
                "Stop the session in a finally block.",
            ),
            '''from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("orders-learning")
    .config("spark.sql.shuffle.partitions", "8")
    .getOrCreate()
)
try:
    print(spark.version)
finally:
    spark.stop()''',
            "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.SparkSession.html",
        ),
        topic(
            "rdd-vs-dataframe",
            "RDD versus DataFrame versus Dataset",
            "Foundations",
            "RDDs are untyped low-level distributed collections. DataFrames are schema-bearing distributed tables optimized by Spark SQL. JVM Datasets add compile-time typing where supported.",
            "Prefer DataFrames/SQL for normal ETL, analytics, and interchange. Use RDDs only for low-level custom distributed logic that higher APIs cannot express safely.",
            "Python rows -> RDD -> tasks, or schema + JVM plan -> Catalyst optimized DataFrame execution.",
            (
                "Start with DataFrame transformations.",
                "Use RDD methods only after proving the DataFrame API is insufficient.",
                "Avoid converting every row to Python objects.",
            ),
            '''rdd = spark.sparkContext.parallelize([("a", 2), ("b", 1)])
df = rdd.toDF(["name", "count"])
df.show()''',
            "https://spark.apache.org/docs/latest/rdd-programming-guide.html",
            cautions="toDF and RDD-to-DataFrame conversions can infer schemas and move Python data; use explicit schemas for production input.",
        ),
        topic(
            "dataframe-schema",
            "Schemas and typed data",
            "Foundations",
            "A DataFrame schema defines names, data types, and nullability. Explicit schemas prevent accidental type inference and detect malformed source data.",
            "Use explicit schemas for external files, streams, APIs, and critical production contracts.",
            "Source rows -> schema parser -> typed Columns -> execution plan.",
            (
                "Define StructType/StructField or a schema DDL string.",
                "Choose source read mode: permissive, dropMalformed, or failFast.",
                "Validate null, range, and required-field contracts.",
            ),
            '''from pyspark.sql.types import IntegerType, StringType, StructField, StructType

schema = StructType([
    StructField("order_id", IntegerType(), nullable=False),
    StructField("status", StringType(), nullable=True),
])
print(schema.simpleString())''',
            "https://spark.apache.org/docs/latest/sql-data-sources-load-save-functions.html",
        ),
        topic(
            "transformations-actions",
            "Transformations, actions, and laziness",
            "Foundations",
            "Transformations build a logical plan. Actions such as collect, count, show, and write trigger jobs and execution.",
            "Design pipelines as transformations and place controlled actions at tests, checks, and sinks.",
            "Transformations -> lazy lineage/DAG -> action -> jobs/stages/tasks.",
            (
                "Build reusable DataFrame transformations.",
                "Inspect an action before calling it.",
                "Never collect large production datasets to the driver.",
            ),
            '''filtered = df.filter("amount >= 0").select("order_id", "amount")
# No Spark job is required merely to create this DataFrame.
print(filtered._jdf.queryExecution().logical())''',
            "https://spark.apache.org/docs/latest/rdd-programming-guide.html#transformations",
            cautions="Calling logical-plan internals is illustrative. Use explain() for user-facing plan inspection.",
        ),
        topic(
            "partitions",
            "Partitions and parallelism",
            "Foundations",
            "A partition is a unit of distributed input and execution. Partition count controls task parallelism, but too many or too few partitions wastes resources.",
            "Size partitions after observing input splits, shuffle volume, executor capacity, skew, and task duration.",
            "DataFrame partitions -> tasks per stage -> executor slots.",
            (
                "Inspect df.rdd.getNumPartitions() for current partition count.",
                "Repartition for parallelism or key distribution; coalesce to reduce output files.",
                "Use Spark UI task metrics before tuning.",
            ),
            '''print("partitions:", df.rdd.getNumPartitions())
balanced = df.repartition("country")
small_output = balanced.coalesce(4)''',
            "https://spark.apache.org/docs/latest/rdd-programming-guide.html#parallelized-collections",
        ),
        topic(
            "spark-ui",
            "Spark UI and application diagnostics",
            "Foundations",
            "Spark UI exposes jobs, stages, tasks, storage, environment, executors, SQL plans, and metrics used to diagnose performance.",
            "Open the UI for slow jobs, skew, spill, executor loss, shuffle failures, and storage inspection.",
            "Application -> driver event server -> jobs/stages/SQL metrics -> operator diagnosis.",
            (
                "Start from Jobs, then the slow SQL execution or stage.",
                "Compare task duration, bytes, shuffle read/write, spill, GC, and failures.",
                "Save the observed bottleneck before changing configuration.",
            ),
            '''print("Spark UI:", spark.sparkContext.uiWebUrl)
df.explain(mode="formatted")''',
            "https://spark.apache.org/docs/latest/monitoring.html",
            "A running SparkSession with UI enabled; managed platforms may proxy the UI.",
        ),
    ),
)


DATAFRAME_SQL = Group(
    "dataframe-sql",
    "DataFrame and Spark SQL",
    "Core transformations, expressions, joins, windows, types, file formats, and catalog use.",
    (
        topic(
            "column-expressions",
            "Column expressions",
            "DataFrame and SQL",
            "Column expressions build typed operations that Catalyst can optimize. Prefer them over Python iteration and Python UDFs.",
            "Use built-in functions for projection, filtering, calculation, parsing, and validation.",
            "Column plan -> Catalyst expression tree -> optimized JVM execution.",
            ("Import pyspark.sql.functions.", "Use col, lit, when, and built-ins.", "Alias final output columns."),
            '''from pyspark.sql import functions as F

result = df.select(
    "order_id",
    F.upper("status").alias("status_upper"),
    (F.col("amount") * F.lit(1.18)).alias("gross"),
)''',
            "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/functions.html",
        ),
        topic(
            "select-filter-project",
            "Select, filter, and projection pushdown",
            "DataFrame and SQL",
            "select and filter specify columns and rows. Catalyst can push supported projections and predicates into capable data sources.",
            "Reduce columns and rows early for scans, joins, network reads, and wide DataFrames.",
            "Logical filter/project -> Catalyst optimizer -> source pushdown when supported.",
            ("Select only needed columns.", "Use non-destructive null handling.", "Verify pushdown through explain."),
            '''result = (
    df.filter(F.col("status") == "PAID")
      .select("order_id", "customer_id", "amount")
)''',
            "https://spark.apache.org/docs/latest/sql-ref-syntax-qry-select.html",
        ),
        topic(
            "null-data-quality",
            "Nulls and data-quality rules",
            "DataFrame and SQL",
            "Spark distinguishes null from strings and NaN. Explicit contracts keep missing values and malformed records visible.",
            "Validate required fields, duplicate keys, allowed values, ranges, and accepted nulls at ingestion boundaries.",
            "Raw DataFrame -> quality rules -> valid/quarantine branches -> metrics.",
            ("Use na.drop only when the policy is understood.", "Use fill with typed defaults carefully.", "Quarantine malformed data rather than hiding it."),
            '''quality = df.select(
    F.col("order_id").isNotNull().alias("has_id"),
    F.col("amount").isNotNull().alias("has_amount"),
    (F.col("amount") >= 0).alias("valid_amount"),
)
print(quality)''',
            "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.na.html",
        ),
        topic(
            "group-aggregation",
            "GroupBy and aggregations",
            "DataFrame and SQL",
            "Grouped aggregations partition data by keys and compute aggregations. They commonly introduce a shuffle and a wide stage.",
            "Compute metrics by dimension, prepare features, or reduce event data to summaries.",
            "Grouped keys -> exchange/shuffle -> partial and final aggregate -> result partitions.",
            ("Choose stable grouping keys.", "Filter before aggregation.", "Inspect skew for dominant keys."),
            '''metrics = (
    df.groupBy("country", "status")
      .agg(
          F.count("*").alias("orders"),
          F.sum("amount").alias("revenue"),
          F.avg("amount").alias("average"),
      )
)''',
            "https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.GroupedData.html",
        ),
        topic(
            "window-functions",
            "Window functions",
            "DataFrame and SQL",
            "Windows calculate values across related rows while retaining row identity. They often require sort and may shuffle by partition columns.",
            "Use windows for rankings, running totals, deduplication, lead/lag, and moving metrics.",
            "Partition rows -> sort -> window function -> row-preserving output.",
            ("Define partitionBy and orderBy.", "Choose row or range frame explicitly.", "Materialize only if reused or diagnostically useful."),
            '''from pyspark.sql.window import Window

latest = Window.partitionBy("order_id").orderBy(F.col("updated_at").desc())
deduplicated = (
    df.withColumn("rn", F.row_number().over(latest))
      .filter("rn = 1")
      .drop("rn")
)''',
            "https://spark.apache.org/docs/latest/api/python/reference/api/pyspark.sql.Window.html",
        ),
        topic(
            "join-strategies",
            "Joins and join strategies",
            "DataFrame and SQL",
            "Joins combine rows by keys using broadcast, sort-merge, shuffled hash, or nested-loop strategies depending on shape and constraints.",
            "Use joins for enrichment and entity resolution. Select keys and filters early and inspect whether the small side is safely broadcast.",
            "Left/right inputs -> key exchange or broadcast -> join iterator -> output.",
            ("Name the join key and cardinality.", "Filter before joining.", "Handle duplicate and null keys explicitly."),
            '''from pyspark.sql import functions as F

enriched = df.alias("o").join(
    F.broadcast(customers.alias("c")),
    F.col("o.customer_id") == F.col("c.id"),
    "left",
)''',
            "https://spark.apache.org/docs/latest/sql-performance-tuning.html#join-strategy-hints-for-sql-queries",
            cautions="A forced broadcast moves the selected side to executors. A large broadcast can cause driver or executor memory failure.",
        ),
        topic(
            "complex-types",
            "Arrays, maps, and structs",
            "DataFrame and SQL",
            "Complex columns can remain nested in Parquet and tables. Higher-order functions process array/map values without converting them to Python.",
            "Use complex types for nested event contracts and avoid costly flatten/reassemble cycles.",
            "Nested values -> built-in SQL/Catalyst expressions -> JVM workers.",
            ("Use struct, array, map, explode, transform, and filter functions.", "Avoid exploding when only one nested field is needed.", "Preserve schema for source contracts."),
            '''from pyspark.sql import functions as F

result = df.select(
    "order_id",
    F.transform("items", lambda x: x.getField("sku")).alias("skus"),
)''',
            "https://spark.apache.org/docs/latest/sql-ref-functions-builtin.html",
        ),
        topic(
            "time-dates",
            "Dates, timestamps, time zones, and windows",
            "DataFrame and SQL",
            "Timestamp behavior depends on epoch instant, local zone, session zone, source format, and daylight-saving rules.",
            "Use event-time and business-time fields for retention, partitioning, windows, and incremental jobs.",
            "Source string/instant -> explicit parse or cast -> normalized UTC/business zone -> typed output.",
            ("Store event time as a typed timestamp.", "Set timezone intentionally.", "Separate event time, processing time, and calendar dates."),
            '''spark.conf.set("spark.sql.session.timeZone", "UTC")
typed = df.withColumn(
    "event_time",
    F.to_timestamp("event_time_text", "yyyy-MM-dd'T'HH:mm:ssXXX"),
)''',
            "https://spark.apache.org/docs/latest/sql-ref-datetime-pattern.html",
        ),
        topic(
            "spark-sql-catalog",
            "Spark SQL, views, and catalog",
            "DataFrame and SQL",
            "Spark SQL exposes SQL queries, temporary/permanent views, databases, tables, and catalog metadata over a shared SessionState.",
            "Use SQL when it improves clarity, portability, or analyst collaboration.",
            "SQL text or DataFrame -> analyzer/catalog -> logical plan -> Catalyst.",
            ("Create a scoped temporary view.", "Query and verify the schema.", "Drop temporary views when lifecycle ownership matters."),
            '''df.createOrReplaceTempView("orders")
summary = spark.sql("""
    SELECT status, COUNT(*) AS total
    FROM orders
    GROUP BY status
""")''',
            "https://spark.apache.org/docs/latest/sql-programming-guide.html",
        ),
        topic(
            "udf-pandas-arrow",
            "Python UDF, Pandas UDF, and Arrow",
            "DataFrame and SQL",
            "Python UDFs cross the JVM/Python boundary. Pandas/Arrow UDFs batch values and can be faster and more memory efficient, but built-in expressions remain the first choice.",
            "Use UDFs only for logic unavailable in Spark SQL, and use Pandas UDFs where batched vectorization helps.",
            "Column batches -> Arrow/Python worker -> serialized batch -> JVM plan.",
            ("Search Spark built-ins first.", "Declare return types explicitly.", "Test nulls, exceptions, and batch limits."),
            '''import pandas as pd
from pyspark.sql.functions import pandas_udf

@pandas_udf("double")
def add_tax(series: pd.Series) -> pd.Series:
    return series * 1.18''',
            "https://spark.apache.org/docs/latest/api/python/user_guide/sql/arrow_pandas.html",
            "PySpark and the matching pandas/pyarrow runtime when executing the example.",
            "Python object serialization and worker memory can dominate. Environment/package parity is required across the driver and executors.",
        ),
    ),
)


ARCHITECTURE = Group(
    "architecture",
    "Execution, Memory, and Performance",
    "Understand jobs, stages, shuffles, storage, AQE, skew, spill, and Spark configuration.",
    (
        topic(
            "driver-executors",
            "Driver, executors, cores, and cluster manager",
            "Architecture",
            "The driver builds plans and schedules tasks. Executors run tasks and hold cached data. A cluster manager allocates application resources.",
            "Diagnose startup, scheduling, failures, memory, serialization, and capacity.",
            "Driver -> cluster manager -> executors -> task slots.",
            ("Trace the driver/executor split.", "Set executor and core counts according to workload and cluster policy.", "Keep large values off the driver."),
            '''print("master:", spark.sparkContext.master)
print("default parallelism:", spark.sparkContext.defaultParallelism)''',
            "https://spark.apache.org/docs/latest/cluster-overview.html",
        ),
        topic(
            "dag-stages-tasks",
            "DAG, jobs, stages, and tasks",
            "Architecture",
            "Actions create jobs. Wide dependencies split jobs into stages; each stage runs one task per partition.",
            "Map a slow stage to plan operators, source partitions, shuffle behavior, and executor slots.",
            "Logical plan -> DAG schedule -> stages -> partition tasks -> action result.",
            ("Open Jobs and SQL in Spark UI.", "Find the stage with high task duration or spill.", "Compare shuffle boundaries with the plan."),
            '''df.filter("amount > 0").groupBy("country").count().explain(mode="formatted")''',
            "https://spark.apache.org/docs/latest/job-scheduling.html",
        ),
        topic(
            "shuffle",
            "Shuffle and wide transformations",
            "Architecture",
            "Shuffle redistributes records across executors, with disk/network writes and reads. Joins, aggregations, distinct, and repartition often create shuffle.",
            "Control shuffle for groupings, joins, repartitioning, and skew. Measure its benefit and cost.",
            "Map output -> shuffle write -> remote exchange -> reduce-side merge/read.",
            ("Reduce source rows and columns first.", "Choose appropriate partition keys.", "Inspect shuffle bytes, spill, and fetch failures."),
            '''joined = large.join(dimensions, "key", "left")
print(joined.rdd.getNumPartitions())''',
            "https://spark.apache.org/docs/latest/sql-performance-tuning.html",
            cautions="A repartition call is itself a shuffle and is not a universal performance fix.",
        ),
        topic(
            "cache-persistence",
            "Cache and persistence",
            "Architecture",
            "persist materializes partitions using a selected storage level; cache is shorthand for the default in-memory/serialized behavior.",
            "Reuse a large intermediate across multiple actions. Release storage after its useful lifetime.",
            "First action -> executor storage -> repeated plans -> unpersist.",
            ("Choose a storage level deliberately.", "Materialize only when reuse exists.", "Unpersist in finally/cleanup paths."),
            '''from pyspark import StorageLevel

prepared = df.filter("status = 'PAID'").persist(StorageLevel.MEMORY_AND_DISK)
prepared.count()
prepared.unpersist()''',
            "https://spark.apache.org/docs/latest/rdd-programming-guide.html#rdd-persistence",
        ),
        topic(
            "explain-catalyst",
            "Catalyst plan and explain",
            "Architecture",
            "Catalyst transforms a logical plan through analysis, optimization, and physical planning.",
            "Inspect a query for joins, scans, filters, exchanges, pushed filters, and post-tuning regression.",
            "Unresolved logical -> analyzed -> optimized -> physical -> executed plan.",
            ("Run explain before and after a change.", "Use formatted or extended mode for readable plans.", "Compare actual UI metrics with the plan."),
            '''df.filter("amount > 100").groupBy("country").sum("amount").explain(
    mode="formatted"
)''',
            "https://spark.apache.org/docs/latest/sql-ref-syntax-qry-explain.html",
        ),
        topic(
            "adaptive-query",
            "Adaptive Query Execution",
            "Architecture",
            "AQE replans stages at runtime using accurate shuffle statistics, combining small partitions and changing join strategies.",
            "Keep AQE enabled unless there is a measured reason. Inspect final executed plans rather than only static plans.",
            "Initial shuffle -> runtime statistics -> coalesce/sort/join strategy replanning -> final execution.",
            ("Verify spark.sql.adaptive.enabled.", "Check final shuffle partition sizes.", "Retain AQE logs in performance evidence."),
            '''spark.conf.set("spark.sql.adaptive.enabled", "true")
print(spark.conf.get("spark.sql.adaptive.enabled"))''',
            "https://spark.apache.org/docs/latest/sql-performance-tuning.html#adaptive-query-execution",
        ),
        topic(
            "skew-spill",
            "Data skew, spill, and stragglers",
            "Architecture",
            "Skew creates a few oversized partitions while spill writes intermediate data to disk after memory pressure.",
            "Diagnose one task taking much longer, large shuffle reads, executor OOM, disk pressure, or dominant keys.",
            "Uneven key distribution -> hot tasks -> memory pressure/spill -> retry or failure.",
            ("Measure per-key and per-partition sizes.", "Filter, broadcast, or salt only after proving skew.", "Compare task quantiles, not only averages."),
            '''key_profile = (
    df.groupBy("customer_id")
      .count()
      .orderBy(F.col("count").desc())
      .limit(20)
)''',
            "https://spark.apache.org/docs/latest/tuning.html",
            cautions="Salting changes partitioning and must also modify join or aggregation keys symmetrically.",
        ),
        topic(
            "serialization-python",
            "Serialization and Python worker overhead",
            "Architecture",
            "JVM-native expressions run efficiently. Python UDFs serialize data to workers, while DataFrame plans can mostly remain in Spark SQL.",
            "Choose JVM expressions first, then Arrow/Pandas batching, and Python workers only when domain logic requires them.",
            "Column data -> optional serialization -> Python worker -> result -> JVM.",
            ("Replace UDFs with built-ins where possible.", "Pin driver/executor package versions.", "Tune worker reuse and memory with evidence."),
            '''# Prefer this expression:
normalized = df.withColumn("status", F.upper(F.trim("status")))

# Use a Python UDF only for unsupported domain logic.''',
            "https://spark.apache.org/docs/latest/api/python/user_guide/performance_tips.html",
        ),
    ),
)


STORAGE_FORMATS = Group(
    "storage-formats",
    "Storage, Formats, and Lakehouse",
    "Parquet/ORC, partitioned tables, Delta/Iceberg/Hudi concepts, medallion layers, CDC, and small files.",
    (
        topic(
            "read-write-files",
            "Read and write files",
            "Storage",
            "Spark uses distributed DataFrameReader/DataFrameWriter connectors for file and table systems.",
            "Ingest source files, exchange data between stages, and publish durable queryable outputs.",
            "Data source -> reader -> schema/DataFrame; DataFrame -> writer -> commits/files.",
            ("Choose an explicit format, path, schema, and mode.", "Prefer saveAsTable for governed tables.", "Use atomic/transactional table formats for updates."),
            '''batch = spark.read.option("header", "true").schema(schema).csv("data/orders")
batch.write.mode("append").format("parquet").save("curated/orders")''',
            "https://spark.apache.org/docs/latest/sql-data-sources-load-save-functions.html",
            "Source/output storage connector and permissions.",
        ),
        topic(
            "parquet-orc",
            "Parquet versus ORC",
            "Storage",
            "Parquet and ORC are columnar formats with compression, statistics, and projection/predicate opportunities. Ecosystem and table engine support should guide the choice.",
            "Use columnar storage for analytics, scans, schema evolution, and warehouse/lakehouse data.",
            "Columns -> row groups/stripes -> compressed pages -> distributed writes.",
            ("Choose format by platform compatibility.", "Partition on low-to-medium-cardinality access keys.", "Avoid excessively small files."),
            '''df.write.mode("overwrite").parquet("warehouse/orders")''',
            "https://spark.apache.org/docs/latest/sql-data-sources-parquet.html",
        ),
        topic(
            "partition-tables",
            "Partitioned tables",
            "Storage",
            "Directory partitioning prunes files using partition columns when queries filter those keys. High-cardinality partitions create too many small files/directories.",
            "Partition by common, stable filters such as date or tenant region.",
            "Table filter -> metadata/file listing -> pruned partition directories -> scan.",
            ("Select low-cardinality query filters.", "Write enough rows per partition/file.", "Compact and repair metadata when required by the table format."),
            '''df.write.mode("append").partitionBy("event_date").parquet("warehouse/events")''',
            "https://spark.apache.org/docs/latest/sql-data-sources-parquet.html#partition-discovery",
            cautions="Partition only when query/filter and write volume justify it. A customer_id or timestamp partition is often too granular.",
        ),
        topic(
            "delta-lake",
            "Delta Lake transaction log",
            "Lakehouse",
            "Delta Lake adds a transaction log over Parquet-like data, enabling ACID table operations, schema evolution, time travel, merge, and optimized maintenance.",
            "Use it for governed lake tables that need updates, deletes, deduplication, ACID jobs, and history.",
            "Readers/writers -> Delta transaction log -> versioned data files.",
            ("Write with the Delta format and compatible extension/runtime.", "Use MERGE for supported CDC/upsert workflows.", "Run optimize/vacuum with retention policy."),
            '''updates.merge() if False else None  # Replace with DeltaTable.forPath(...).alias("t").merge(...)
delta_path = "lake/orders_delta"
df.write.format("delta").mode("append").save(delta_path)''',
            "https://docs.delta.io/latest/",
            "Compatible Delta Lake packages/runtime and a supported storage/catalog.",
            "Do not run VACUUM or lower retention without understanding time travel, active readers, and recovery policy.",
        ),
        topic(
            "iceberg",
            "Apache Iceberg tables",
            "Lakehouse",
            "Iceberg is an open table format with snapshots, metadata, partition evolution, ACID commits, schema evolution, and multi-engine catalog integration.",
            "Choose it for portable lakehouse tables across supported engines and catalogs.",
            "Catalog -> Iceberg metadata snapshots -> manifest lists/files -> data files.",
            ("Register the Iceberg catalog and Spark extensions.", "Create or register an Iceberg table.", "Use metadata procedures for expire/rewrite maintenance."),
            '''# Requires Iceberg Spark runtime and configured catalog.
spark.sql("CREATE TABLE IF NOT EXISTS lake.orders (id BIGINT, amount DECIMAL(18,2)) USING iceberg")''',
            "https://iceberg.apache.org/docs/latest/spark-getting-started/",
            "Matching Iceberg Spark runtime, catalog, storage, and configuration.",
            "The exact SQL and catalog behavior depend on configured catalog type and Iceberg version.",
        ),
        topic(
            "small-files",
            "Small-file problem and compaction",
            "Storage",
            "Streaming and highly parallel writes can create many small files, increasing listing, task, and metadata overhead.",
            "Observe high file counts, short tasks, slow planning, or frequent append writes.",
            "Many partition files -> compaction/rewrite -> fewer right-sized files.",
            ("Measure file count and median size.", "Tune writer partitions and batch frequency.", "Use table-native optimize/compact maintenance."),
            '''files = spark.read.format("binaryFile").load("curated/orders")
files.agg(
    F.count("*").alias("files"),
    F.avg("length").alias("average_bytes"),
).show()''',
            "https://spark.apache.org/docs/latest/sql-performance-tuning.html",
        ),
        topic(
            "medallion-lakehouse",
            "Bronze, silver, and gold layers",
            "Data Architecture",
            "Medallion architecture separates immutable/raw ingestion, cleaned/conformed data, and analytics/business models.",
            "Use layered ownership for replay, quality, governance, and independent consumption.",
            "Raw sources -> bronze -> validated silver -> business gold -> serving/ML.",
            ("Preserve source fidelity in bronze.", "Apply schema and data-quality gates in silver.", "Publish semantic aggregates in gold."),
            '''layers = {
    "bronze": "append raw + ingestion metadata",
    "silver": "typed, deduplicated, quality checked",
    "gold": "business aggregates and serving models",
}
print(layers)''',
            "https://docs.databricks.com/lakehouse/index.html",
            "No runtime requirement; organizational and platform implementation varies.",
        ),
        topic(
            "cdc-upserts",
            "CDC, incremental loads, and idempotent upserts",
            "Data Architecture",
            "Incremental pipelines process inserts, updates, deletes, and watermarks from a checkpointed source while avoiding duplicates on retry.",
            "Use for operational replication, dimensional history, and efficient large-table refreshes.",
            "CDC log + current table -> deterministic merge key -> versioned target -> committed watermark.",
            ("Choose a stable key and ordering field.", "Store the last committed offset/watermark.", "Handle delete and late-event policies."),
            '''incoming = df.withColumn("sequence", F.col("sequence").cast("long"))
latest = Window.partitionBy("order_id").orderBy(F.col("sequence").desc())
latest_changes = incoming.withColumn("rn", F.row_number().over(latest)).where("rn = 1")''',
            "https://docs.delta.io/latest/delta-update.html",
            cautions="A transaction and table-format-specific MERGE is required for atomic upsert; windowing alone does not commit a merge.",
        ),
    ),
)


STREAMING = Group(
    "structured-streaming",
    "Structured Streaming",
    "Unbounded DataFrames, sources, sinks, checkpoints, triggers, watermarks, state, and streaming cloud services.",
    (
        topic(
            "streaming-model",
            "Structured Streaming model",
            "Streaming",
            "Structured Streaming applies DataFrame operations to an unbounded table and incrementally processes newly arrived data.",
            "Use it for continuously arriving files/events when small bounded micro-batches or supported continuous behavior fit the latency requirement.",
            "Source offsets -> incremental batches -> unchanged DataFrame plan -> sink + checkpoint.",
            ("Choose a source and schema.", "Define a pure incremental query.", "Use a durable checkpoint and a sink with documented semantics."),
            '''query = (
    stream_df.writeStream
    .format("memory")
    .queryName("live_orders")
    .outputMode("append")
    .start()
)''',
            "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html",
            cautions="The memory sink is for development, not durable production use.",
        ),
        topic(
            "checkpoint-recovery",
            "Checkpoint, offsets, and recovery",
            "Streaming",
            "A checkpoint stores source offsets, stream metadata, and state needed to restart a query.",
            "Use one durable and exclusive checkpoint per production query and retain it for the query's recovery policy.",
            "Query progress -> checkpoint metadata -> restart -> resume from last committed source offsets.",
            ("Store checkpoints in durable shared storage.", "Do not reuse a checkpoint across different query logic.", "Monitor last progress and backlog."),
            '''query = (
    stream_df.writeStream
    .option("checkpointLocation", "checkpoints/orders")
    .format("delta")
    .start("lake/orders_stream")
)''',
            "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html#recovering-from-failures-with-checkpointing",
            "A streaming-capable input, Delta sink/runtime, and durable checkpoint storage.",
        ),
        topic(
            "watermarks",
            "Event time and watermarks",
            "Streaming",
            "A watermark defines how late an event may arrive before state can be discarded for event-time operations.",
            "Use it for late files/events, event-time windows, stream-stream joins, and bounded state.",
            "Event timestamps -> lateness rule -> event-time window/state -> state eviction.",
            ("Choose latency from source lateness, not an arbitrary number.", "Apply watermark before stateful grouping/join.", "Monitor late and dropped records."),
            '''bounded = (
    stream_df
    .withWatermark("event_time", "10 minutes")
    .groupBy(F.window("event_time", "5 minutes"), "status")
    .count()
)''',
            "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html#handling-late-data-and-watermarking",
        ),
        topic(
            "streaming-state",
            "Stateful streaming and deduplication",
            "Streaming",
            "Stateful aggregations, joins, and deduplication retain keys across batches. State size must be bounded and recoverable.",
            "Deduplicate IDs, maintain running aggregates, and join events with event-time constraints.",
            "Incoming micro-batch + prior state -> update -> output + checkpointed state.",
            ("Choose a bounded watermark.", "Use a reliable unique key.", "Track state store memory and operator latency."),
            '''clean = (
    stream_df
    .withWatermark("event_time", "1 hour")
    .dropDuplicates(["event_id"])
)''',
            "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html#streaming-deduplication",
        ),
        topic(
            "output-modes",
            "Append, update, and complete output modes",
            "Streaming",
            "Output mode determines which rows are emitted from each incremental query. Sink and query type restrict valid modes.",
            "Select append for event streams, update for changed aggregate state, and complete when a finite aggregate table is intended and supported.",
            "New batch result + prior state -> sink-visible subset defined by output mode.",
            ("Understand sink support.", "Pair complete mode with finite/unbounded-state risk analysis.", "Test restarts and duplicate semantics."),
            '''writer = (
    bounded.writeStream
    .outputMode("update")
    .format("console")
    .option("checkpointLocation", "checkpoints/windowed")
)''',
            "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html#output-modes",
        ),
        topic(
            "kafka-kinesis",
            "Kafka, MSK, and Amazon Kinesis",
            "AWS Streaming",
            "Spark streams from Kafka-compatible endpoints and has connector options for Kinesis. MSK is managed Apache Kafka on AWS.",
            "Use Kafka/MSK for offseted topics, Kinesis for AWS stream integration, and EventBridge/S3 for other event patterns.",
            "Broker/stream -> Spark source connector -> decoded records -> analytics/sink + source offsets.",
            ("Configure connectivity and IAM/TLS/SASL outside code.", "Store consumer offsets in the Spark checkpoint.", "Decode payloads with a schema."),
            '''# Kafka/MSK; credentials and endpoints belong in runtime configuration.
kafka = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "BROKER_ENDPOINTS")
    .option("subscribe", "orders")
    .load()
    .selectExpr("CAST(key AS STRING)", "CAST(value AS STRING)")
)''',
            "https://spark.apache.org/docs/latest/structured-streaming-kafka-integration.html",
            "Compatible Kafka connector, network route, authentication, and broker endpoint.",
            "Do not store broker secrets in source. Kinesis requires a matching connector and service configuration.",
        ),
        topic(
            "event-hubs",
            "Azure Event Hubs and Kafka endpoint",
            "Azure Streaming",
            "Azure Event Hubs supports Kafka-compatible clients and Azure-native connection options. Spark deployments often consume the compatible endpoint with connector configuration.",
            "Use Event Hubs for Azure event ingestion where Kafka ecosystem compatibility and managed partitions are useful.",
            "Event Hubs namespace/hub -> Kafka-compatible or native connector -> Spark stream -> lake/table sink.",
            ("Use workload identity/managed identity or a secret manager.", "Match consumer group and partitions.", "Store Spark offsets/checkpoint state durably."),
            '''# Endpoint/auth are runtime secrets; this is the shared Kafka-shaped boundary.
events = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "EVENTHUB_KAFKA_ENDPOINT")
    .option("subscribe", "orders")
    .load()
)''',
            "https://learn.microsoft.com/azure/event-hubs/event-hubs-for-kafka-ecosystem-overview",
            "Supported Event Hubs Kafka endpoint/connector, network path, and managed authentication.",
            "Do not assume every Spark/Kafka property is accepted by every Event Hubs tier or connector version.",
        ),
    ),
)


ML = Group(
    "spark-ml",
    "Spark ML and Feature Engineering",
    "MLlib pipelines, transformers, estimators, vectors, evaluation, model tracking, and distributed training boundaries.",
    (
        topic(
            "ml-pipeline",
            "Pipelines, transformers, and estimators",
            "Spark ML",
            "Spark ML organizes feature transformations and models into PipelineStage objects. Transformers add columns; estimators learn a fitted Model.",
            "Create repeatable train/transform workflows and deploy the same fitted pipeline to batch or streaming DataFrames.",
            "Raw DataFrame -> StringIndexer/VectorAssembler -> estimator -> fitted PipelineModel -> scored rows.",
            ("Split data before fitting.", "Keep transformer order explicit.", "Save/load a fitted pipeline under version control policy."),
            '''from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler

pipeline = Pipeline(stages=[
    StringIndexer(inputCol="category", outputCol="category_index"),
    VectorAssembler(inputCols=["amount", "category_index"], outputCol="features"),
])
model = pipeline.fit(train_df)''',
            "https://spark.apache.org/docs/latest/ml-pipeline.html",
        ),
        topic(
            "feature-vectors",
            "Feature vectors and encoders",
            "Spark ML",
            "MLlib algorithms consume vector features. Indexers, one-hot encoders, bucketizers, scalers, and text transformers produce explicit feature columns.",
            "Prepare numeric/categorical/text fields for distributed ML or export to a downstream model service.",
            "Typed columns -> deterministic transformations -> vector column.",
            ("Fit encoders on training data only.", "Handle unseen labels.", "Inspect vector and feature-name metadata."),
            '''from pyspark.ml.feature import StandardScaler

scaler = StandardScaler(inputCol="features", outputCol="scaled_features")
scaled_model = scaler.fit(train_df)''',
            "https://spark.apache.org/docs/latest/ml-features.html",
        ),
        topic(
            "classification-evaluation",
            "Classification and evaluation",
            "Spark ML",
            "Distributed models are evaluated on held-out data with relevant metrics and confidence/calibration checks.",
            "Use classification for categorical outcomes with enough distributed training data and stable feature contracts.",
            "Train split -> classifier.fit -> predictions -> metric + slice analysis -> registered decision.",
            ("Split deterministically or use time-aware validation.", "Choose metric for class imbalance.", "Evaluate groups/slices, not only aggregate score."),
            '''from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator

classifier = LogisticRegression(featuresCol="features", labelCol="label")
fitted = classifier.fit(train_df)
predictions = fitted.transform(test_df)
auc = BinaryClassificationEvaluator(labelCol="label").evaluate(predictions)
print(auc)''',
            "https://spark.apache.org/docs/latest/ml-classification-regression.html",
        ),
        topic(
            "mlflow",
            "MLflow experiment and model tracking",
            "MLOps",
            "MLflow can track parameters, metrics, artifacts, and registered models. Spark can train features/models while MLflow records metadata.",
            "Track reproducible data/model runs, compare candidates, and stage/serve approved artifacts.",
            "Spark run -> metrics/artifacts -> MLflow tracking server/registry.",
            ("Log code/data/config versions.", "Register only reviewed models.", "Record input schema and production metrics."),
            '''# Requires an MLflow package and configured tracking URI.
import mlflow

with mlflow.start_run():
    mlflow.log_param("max_iter", 20)
    mlflow.log_metric("auc", 0.91)''',
            "https://mlflow.org/docs/latest/index.html",
            "MLflow installed and configured; no network request occurs until the snippet runs.",
            "Do not log raw private training data. Tracking/registry access and production approval are separate concerns.",
        ),
        topic(
            "distributed-ml-boundary",
            "When not to use Spark ML",
            "ML Architecture",
            "Spark ML is valuable for large tabular distributed workloads. Deep learning, real-time low-latency inference, or one-machine training may fit other frameworks and serving systems.",
            "Choose the engine from data size, algorithm distribution, latency, hardware, and operational requirements.",
            "Feature/data system -> chosen training runtime -> model artifact -> serving path.",
            ("Benchmark data movement and model fit.", "Prefer a single-machine runtime for small data when appropriate.", "Define online/offline feature parity."),
            '''decision = {
    "rows": 10_000_000,
    "requires_gpu": False,
    "distributed_features": True,
}
use_spark_ml = decision["distributed_features"] and not decision["requires_gpu"]
print(use_spark_ml)''',
            "https://spark.apache.org/mllib/",
            "No Spark runtime needed for this decision example.",
        ),
    ),
)


TESTING_OPS = Group(
    "testing-ops",
    "Testing, Packaging, and Operations",
    "Local tests, Spark Connect, environments, packaging, logs, deployment, config, and production runbooks.",
    (
        topic(
            "local-test-session",
            "Local Spark test session",
            "Testing",
            "A session-scoped local Spark fixture provides deterministic small DataFrames for unit/integration tests.",
            "Test transformations in CI without a full cluster when the logic and serializers can run locally.",
            "Test runner -> local SparkSession -> small DataFrame -> assertions -> stop.",
            ("Use one session fixture.", "Set local threads and shuffle partitions small.", "Stop the session after tests."),
            '''from pyspark.sql import SparkSession

def create_test_spark():
    return (
        SparkSession.builder.master("local[2]")
        .appName("tests")
        .config("spark.sql.shuffle.partitions", "2")
        .getOrCreate()
    )''',
            "https://spark.apache.org/docs/latest/api/python/getting_started/testing_pyspark.html",
            "PySpark and Java installed in the test environment.",
        ),
        topic(
            "assert-dataframes",
            "Assert DataFrames without collect mistakes",
            "Testing",
            "Tests compare schema and bounded result data, but production transforms must still avoid large driver collections.",
            "Use tiny fixtures, explicit expected rows, schema checks, and row count/quality checks.",
            "Test DataFrames -> schema + normalized bounded rows -> assertion.",
            ("Use collect only on tiny fixtures.", "Compare types, nullability as needed, and order explicitly.", "Assert duplicate and quality behavior."),
            '''from pyspark.testing import assertDataFrameEqual

expected = spark.createDataFrame([("A",)], ["status"])
assertDataFrameEqual(actual, expected)''',
            "https://spark.apache.org/docs/latest/api/python/reference/pyspark.testing.html",
            "A PySpark version that includes pyspark.testing helpers.",
        ),
        topic(
            "packaging",
            "Packaging jobs and dependencies",
            "Operations",
            "A Spark application packages Python modules, dependencies, and environment metadata that must match across driver and executors.",
            "Submit jobs reproducibly to managed or self-managed Spark clusters.",
            "Wheel/source package + dependency lock -> submission -> driver/executors.",
            ("Build a wheel or submit a dependency archive.", "Pin Spark/Python/connector versions.", "Keep secrets and platform config outside the package."),
            '''# Source-tree import pattern; package with the project's chosen build tool.
from my_project.jobs.orders import transform_orders

result = transform_orders(input_df)''',
            "https://spark.apache.org/docs/latest/submitting-applications.html",
            "A build/packaging tool and the target cluster's supported Python runtime.",
        ),
        topic(
            "spark-submit",
            "spark-submit and cluster jobs",
            "Operations",
            "spark-submit sends an application and its resources to a Spark master or managed cluster scheduler.",
            "Submit production batch jobs, pass external configuration, and select packages/connectors.",
            "Application files -> spark-submit -> cluster manager -> driver + executors.",
            ("Submit the main Python file and package archive.", "Pass non-secret config and references.", "Capture application ID, exit code, and logs."),
            '''command = [
    "spark-submit",
    "--master", "CLUSTER_MASTER",
    "--conf", "spark.sql.shuffle.partitions=200",
    "jobs/main.py",
]
print(" ".join(command))''',
            "https://spark.apache.org/docs/latest/submitting-applications.html",
            "spark-submit on a configured machine; this example does not execute it.",
        ),
        topic(
            "spark-connect",
            "Spark Connect",
            "Operations",
            "Spark Connect decouples a thin Python client from a remote Spark server and provides dataframe execution over a protocol.",
            "Use it for interactive/client-server development, notebooks, isolated clients, or managed environments supporting Connect.",
            "Python client -> Spark Connect RPC -> remote Spark server -> cluster plan/tasks.",
            ("Use a compatible server/client version.", "Configure endpoint/auth through platform controls.", "Confirm supported APIs before migration."),
            '''from pyspark.sql import SparkSession

remote = SparkSession.builder.remote("sc://SPARK_CONNECT_HOST:15002").getOrCreate()
print(remote.range(1).count())''',
            "https://spark.apache.org/docs/latest/spark-connect-overview.html",
            "A Spark Connect-compatible client, server, endpoint, and network/authentication.",
            "Not all JVM APIs, RDD behavior, or Spark extensions are available through Connect.",
        ),
        topic(
            "config-secrets",
            "Configuration, environment, and secrets",
            "Operations",
            "Runtime configuration controls Spark and platform behavior; credentials should come from workload identity or a secret manager.",
            "Deploy one code artifact across DEV/QA/PROD with explicit environment config and no embedded secrets.",
            "Platform secret/config service -> process environment/reference -> Spark configuration -> connectors.",
            ("Validate allowed keys and required values.", "Inject secret references at runtime.", "Redact logs and exception output."),
            '''import os

required = ["CATALOG_NAME", "SOURCE_URI"]
missing = [key for key in required if key not in os.environ]
if missing:
    raise RuntimeError(f"Missing configuration: {missing}")
catalog = os.environ["CATALOG_NAME"]''',
            "https://spark.apache.org/docs/latest/configuration.html",
            "Python standard library; actual secret storage is platform-specific.",
        ),
        topic(
            "observability",
            "Logs, metrics, application IDs, and runbooks",
            "Operations",
            "Reliable Spark operations correlate application ID, job/stage, storage partition, source offsets, and business batch ID with logs and metrics.",
            "Investigate retries, failed executors, slow stages, streaming lag, and data-quality failures.",
            "Spark events/metrics + app logs -> observability system -> alert/runbook -> operator.",
            ("Emit one redacted correlation structure.", "Link logs to application and batch IDs.", "Alert on stage failure, lag, quality, and cost thresholds."),
            '''run = {
    "application_id": "spark-app-id",
    "batch_id": "batch-2026-12-07",
    "records_in": 1200,
    "status": "succeeded",
}
print(run)''',
            "https://spark.apache.org/docs/latest/monitoring.html",
            "No external library for the local record; integrate the real monitoring platform separately.",
        ),
    ),
)


AWS = Group(
    "aws",
    "AWS and PySpark",
    "S3, EMR, Glue, Athena, MSK/Kinesis, IAM, Lake Formation, Redshift, and cost-aware AWS usage.",
    (
        topic(
            "aws-s3",
            "Read and write Amazon S3",
            "AWS",
            "Spark uses an S3 connector with a configured Hadoop filesystem implementation to read and write S3 paths.",
            "Use S3 as an object-store source or lake output for EMR, Glue, Databricks, or self-managed Spark on AWS.",
            "Spark -> S3A connector -> IAM/workload credentials -> S3 prefix/bucket.",
            ("Prefer workload roles over static keys.", "Select region, bucket/prefix, encryption, and endpoint policy.", "Use table formats and compact files for frequent updates."),
            '''s3_df = spark.read.parquet("s3a://DATA_BUCKET/lake/orders/")
s3_df.write.mode("append").parquet("s3a://DATA_BUCKET/curated/orders/")''',
            "https://docs.aws.amazon.com/emr/latest/ManagementGuide/emr-plan-file-systems.html",
            "AWS network path, workload role, bucket policy, and an S3-capable Spark distribution.",
            "Do not embed access keys. Exact connector behavior differs among EMR, Glue, Databricks, and open-source Spark.",
        ),
        topic(
            "aws-emr",
            "Amazon EMR",
            "AWS",
            "EMR runs managed Apache Spark on EC2, EKS, or serverless deployment options with AWS-integrated storage, logging, networking, and IAM.",
            "Use EMR for open Spark/Hadoop control, customizable cluster runtimes, transient or long-running jobs, and broad AWS integration.",
            "EMR release -> Spark/YARN/EC2/EKS -> S3/HMS/catalog/connectors.",
            ("Choose EC2, EKS, or EMR Serverless based on operations and workload.", "Use instance fleets, Spot where safe, and autoscaling.", "Submit jobs and logs through an audited platform."),
            '''emr_job = {
    "runtime": "approved EMR release",
    "input": "s3a://DATA_BUCKET/raw/orders/",
    "role": "workload-role-reference",
}
print(emr_job)''',
            "https://docs.aws.amazon.com/emr/latest/ReleaseGuide/emr-spark.html",
            "An EMR release, network, IAM role, job submission mechanism, and supported dependencies.",
        ),
        topic(
            "aws-glue",
            "AWS Glue Spark jobs",
            "AWS",
            "Glue provides serverless Spark jobs, Data Catalog, crawlers, and integration features. Glue's Spark runtime may have platform-specific behavior and APIs.",
            "Use Glue for serverless Spark ETL connected to S3 and the AWS Data Catalog.",
            "Glue job -> managed Spark workers -> Glue Catalog/S3 -> CloudWatch/job metrics.",
            ("Select worker type and job parameters.", "Use a Glue-compatible catalog and connector set.", "Separate ETL job code from GlueContext-specific glue code when portability matters."),
            '''def process_orders(df):
    return df.filter("status = 'PAID'")

# DynamicFrame-to-DataFrame conversion occurs in a real Glue job runtime.
result = process_orders(input_df)''',
            "https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-libraries.html",
            "A configured AWS Glue job, role, network path, and matching runtime.",
            "GlueContext and bookmarks are AWS-specific. Portability requires keeping core transforms DataFrame-based.",
        ),
        topic(
            "aws-catalog-governance",
            "Glue Data Catalog, Lake Formation, and Athena",
            "AWS",
            "Glue Data Catalog stores table metadata. Lake Formation governs data-lake access. Athena queries S3-backed tables with a serverless SQL engine.",
            "Publish governed lake tables that multiple analytics services and PySpark clients can discover.",
            "PySpark table -> Glue metadata -> Lake Formation grants -> Athena or Spark readers.",
            ("Choose a catalog and database naming convention.", "Grant least-privilege table/column access.", "Validate engine-compatible table formats and schemas."),
            '''spark.sql("SHOW DATABASES")
catalog_table = "approved_catalog.analytics.orders"
print(catalog_table)''',
            "https://docs.aws.amazon.com/lake-formation/latest/dg/what-is-lake-formation.html",
            "Glue/Lake Formation configuration and a Spark client integrated with the chosen catalog.",
        ),
        topic(
            "aws-streams",
            "MSK and Kinesis with Spark",
            "AWS Streaming",
            "Kafka/MSK and Kinesis supply ordered partition streams. PySpark consumers decode events and checkpoint offsets durably.",
            "Use event streaming on AWS with a managed source and a lake/warehouse sink.",
            "MSK/Kinesis -> connector/IAM/network -> Structured Streaming -> Delta/Iceberg/S3/table.",
            ("Select stream and consumer identity.", "Use durable checkpoint paths and source offset behavior.", "Monitor lag, retries, and poison messages."),
            '''kinesis_note = {
    "source": "MSK or Kinesis connector",
    "checkpoint": "s3a://DATA_BUCKET/checkpoints/orders",
    "auth": "workload IAM role",
}
print(kinesis_note)''',
            "https://docs.aws.amazon.com/msk/latest/developerguide/spark.html",
            "Matching stream connector, IAM, network, and AWS service configuration.",
        ),
        topic(
            "aws-redshift",
            "Amazon Redshift integration",
            "AWS Warehouse",
            "Spark and Redshift can exchange data through a supported connector, JDBC, or staged S3 paths.",
            "Use Redshift for warehouse serving/BI after Spark prepares curated or gold data.",
            "Curated DataFrame -> staged S3/connector -> Redshift table -> BI/SQL.",
            ("Choose staged or supported pushdown connector path.", "Use workload identities and scoped grants.", "Minimize row-by-row JDBC writes."),
            '''warehouse_write = {
    "source": "curated DataFrame",
    "target": "analytics.orders_daily",
    "method": "approved Redshift Spark connector",
}
print(warehouse_write)''',
            "https://docs.aws.amazon.com/redshift/latest/dg/spark-redshift-connector.html",
            "A compatible Redshift/Spark connector, cluster/workgroup, IAM, network, and staging bucket.",
        ),
    ),
)


AZURE = Group(
    "azure",
    "Azure, Fabric, and Databricks",
    "ADLS, Azure Databricks, Synapse, Fabric, Event Hubs, Entra, Key Vault, and OneLake/Catalog equivalents.",
    (
        topic(
            "azure-adls",
            "Read and write Azure Data Lake Storage",
            "Azure",
            "Spark accesses ADLS Gen2 through the ABFS driver in compatible runtimes using storage account, container, path, and identity.",
            "Use ADLS as the source or lakehouse object store in Databricks, Synapse, Fabric, HDInsight, or other Spark services.",
            "Spark -> ABFS connector -> Entra/managed identity -> storage account/container/path.",
            ("Grant storage data roles to the workload identity.", "Use hierarchical namespace and consistent path conventions.", "Keep secrets in Key Vault or workload identity."),
            '''adls_df = spark.read.parquet(
    "abfss://CONTAINER@STORAGE.dfs.core.windows.net/lake/orders/"
)''',
            "https://learn.microsoft.com/azure/storage/blobs/data-lake-storage-access-control-model",
            "Compatible ABFS driver, DNS/network access, and Entra/storage permissions.",
            "Do not embed storage account keys. Runtime endpoint behavior and identity setup vary by Azure platform.",
        ),
        topic(
            "azure-databricks",
            "Azure Databricks",
            "Azure",
            "Azure Databricks provides a managed lakehouse and Spark runtime with clusters/jobs, Unity Catalog, Delta Lake, notebooks, and governance integrations.",
            "Use Databricks for collaborative PySpark, Delta Lake, ML, streaming, and governed lakehouse workloads.",
            "Notebook/job -> Databricks Runtime -> cluster/SQL warehouse -> ADLS/Delta/Unity Catalog.",
            ("Choose a supported runtime.", "Use all-purpose for development and job compute for production.", "Manage tables and grants through Unity Catalog."),
            '''table = spark.table("approved_catalog.analytics.orders")
metrics = table.groupBy("status").count()
metrics.show()''',
            "https://learn.microsoft.com/azure/databricks/",
            "An Azure Databricks workspace, compatible runtime, compute policy, storage, and catalog privileges.",
        ),
        topic(
            "unity-catalog",
            "Unity Catalog and table governance",
            "Azure/Databricks",
            "Unity Catalog centralizes catalog/schema/table governance, identity, lineage, audit, and storage access for supported Databricks workloads.",
            "Manage governed Spark tables, functions, models, and volumes across workspaces.",
            "Identity -> metastore/catalog/schema/table -> storage credential/external location -> Spark execution.",
            ("Use three-level names: catalog.schema.table.", "Grant least privilege.", "Use managed identities and storage external locations."),
            '''spark.sql("SHOW CATALOGS").show()
orders = spark.table("CATALOG.SCHEMA.orders")''',
            "https://learn.microsoft.com/azure/databricks/data-governance/unity-catalog/",
            "Unity Catalog-enabled Databricks workspace, metastore, identity, and required grants.",
        ),
        topic(
            "azure-synapse",
            "Azure Synapse Spark",
            "Azure",
            "Synapse Spark pools provide managed Apache Spark integrated with Synapse workspaces, ADLS, notebooks, pipelines, and SQL engines.",
            "Use Synapse when Spark is one component of a wider Synapse analytics/orchestration workspace.",
            "Synapse pipeline/notebook -> Spark pool -> linked storage/services -> SQL/Power BI endpoints.",
            ("Choose a Spark pool and compatible package version.", "Use workspace managed identity.", "Separate interactive pools from production scheduling policy."),
            '''df = spark.read.parquet(
    "abfss://CONTAINER@STORAGE.dfs.core.windows.net/silver/orders/"
)''',
            "https://learn.microsoft.com/azure/synapse-analytics/spark/apache-spark-overview",
            "Synapse workspace, Spark pool, linked ADLS identity, and package/runtime compatibility.",
        ),
        topic(
            "microsoft-fabric",
            "Microsoft Fabric and OneLake",
            "Azure",
            "Fabric unifies Lakehouses, Warehouses, Data Engineering, Data Science, real-time services, and Power BI around OneLake.",
            "Use Fabric when teams want integrated Microsoft data/BI services and managed Spark notebooks/jobs.",
            "Fabric notebook/job -> managed Spark -> OneLake lakehouse/table -> downstream warehouse/Power BI.",
            ("Use lakehouse tables and OneLake paths exposed by Fabric.", "Follow workspace/domain permissions.", "Avoid hardcoding tenant or workspace paths."),
            '''# In a Fabric notebook, table resolution may be provided by the active lakehouse.
orders = spark.table("lakehouse.orders") if False else input_df
print(orders)''',
            "https://learn.microsoft.com/fabric/data-engineering/",
            "A Fabric workspace, capacity, lakehouse, and Spark runtime.",
            "Fabric abstractions and notebook variables are platform-specific; validate the active lakehouse and supported runtime.",
        ),
        topic(
            "azure-identity-secrets",
            "Managed identity, Key Vault, and secrets",
            "Azure Security",
            "Azure workloads can use Entra managed identity and Key Vault-backed secret references instead of keys in source or notebooks.",
            "Access ADLS, Event Hubs, databases, registries, and APIs with least privilege.",
            "Spark workload -> managed identity/service principal -> Key Vault/resource RBAC -> approved connector.",
            ("Prefer managed identity.", "Use workload-specific RBAC and secret scopes/integration.", "Redact values and rotate external credentials."),
            '''identity_plan = {
    "identity": "workload-managed-identity",
    "secret": "vault-reference-not-value",
    "resource": "approved-data-service",
}
print(identity_plan)''',
            "https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview",
        ),
    ),
)


PLATFORMS = Group(
    "platforms",
    "PySpark Platform Choice",
    "Choose local, Standalone, YARN, Kubernetes, Databricks, EMR, Glue, Synapse, Fabric, or Spark Connect.",
    (
        topic(
            "local-development",
            "Local mode for development",
            "Platforms",
            "local[N] starts Spark in one process with multiple worker threads and uses local filesystem/storage.",
            "Develop transformations, unit test, and reproduce small failures before paying for a cluster.",
            "Python process -> local Spark driver/executors -> local tasks.",
            ("Pin Java/Python/Spark versions.", "Use tiny representative fixtures.", "Keep cluster-only behavior separately integration tested."),
            '''spark = SparkSession.builder.master("local[4]").appName("dev").getOrCreate()''',
            "https://spark.apache.org/docs/latest/running-on-yarn.html",
        ),
        topic(
            "standalone-yarn-k8s",
            "Standalone, YARN, and Kubernetes",
            "Platforms",
            "Standalone is Spark's own scheduler; YARN is common with Hadoop platforms; Kubernetes provides container-native scheduling.",
            "Choose by existing platform, operations, isolation, autoscaling, and storage/security integration.",
            "spark-submit -> selected cluster manager -> executors/driver pods/containers -> storage.",
            ("Verify connector and cluster-manager support.", "Package driver/executor dependencies consistently.", "Set termination, restart, and resource policy."),
            '''platforms = {
    "standalone": "simple Spark-owned cluster",
    "yarn": "Hadoop and enterprise queue integration",
    "kubernetes": "container scheduling and namespace isolation",
}
print(platforms)''',
            "https://spark.apache.org/docs/latest/cluster-overview.html",
        ),
        topic(
            "platform-comparison",
            "AWS, Azure, and vendor-neutral mapping",
            "Platforms",
            "Cloud services solve the same broad concerns with different product boundaries: object storage, catalog, managed Spark, streaming, identity, secrets, warehouse, and observability.",
            "Choose a portable architecture while accepting deliberate platform adapters at infrastructure boundaries.",
            "Core PySpark job -> storage/catalog/identity/stream/warehouse adapters -> cloud service.",
            ("Keep transform code DataFrame-centric.", "Isolate cloud paths and SDK calls.", "Verify region, connector, identity, and support matrix."),
            '''mapping = {
    "object": ("S3", "ADLS Gen2", "OneLake"),
    "managed_spark": ("EMR/Glue", "Databricks/Synapse/Fabric"),
    "stream": ("MSK/Kinesis", "Event Hubs"),
    "identity": ("IAM", "Entra/Managed Identity"),
    "secret": ("Secrets Manager/KMS", "Key Vault"),
}
print(mapping)''',
            "https://spark.apache.org/docs/latest/",
            "No runtime for the mapping example; real services require platform configuration.",
        ),
        topic(
            "databricks-multicloud",
            "Databricks on AWS, Azure, and GCP",
            "Platforms",
            "Databricks is a vendor lakehouse platform available across major clouds, with cloud-specific identity, networking, storage, and billing integrations.",
            "Use it when the same Spark/Delta/Unity Catalog operating model is valuable while the surrounding cloud differs.",
            "Databricks workspace -> cloud compute/network -> cloud object store/catalog -> BI/ML serving.",
            ("Select the correct cloud deployment.", "Use native identity and external locations.", "Keep DBFS/cloud paths and runtime-specific dependencies explicit."),
            '''deployment = {
    "aws": "S3 + IAM",
    "azure": "ADLS + Entra",
    "gcp": "GCS + Google IAM",
}
print(deployment)''',
            "https://docs.databricks.com/",
        ),
        topic(
            "platform-selection",
            "How to choose a PySpark platform",
            "Platform Selection",
            "Platform selection follows existing cloud commitments, data governance, operations, latency, cost, connectors, team skills, and portability—not Spark brand preference alone.",
            "Make an evidenced platform choice or migration plan.",
            "Requirements -> weighted matrix -> proof-of-concept -> SLA/cost/security gates.",
            ("List hard constraints first.", "Run representative input/transform/output POCs.", "Compare operating cost and recovery, not only spark-submit price."),
            '''requirements = {
    "cloud": "AWS or Azure",
    "streaming_seconds": 60,
    "governance": "catalog + row/column policy",
    "team": "small platform team",
}
print(requirements)''',
            "https://spark.apache.org/docs/latest/cluster-overview.html",
            "No runtime; decision data should come from the organization.",
        ),
    ),
)


PRODUCTION = Group(
    "production",
    "Production Data Engineering",
    "Reliability, data contracts, observability, cost, security, migration, and incident investigation.",
    (
        topic(
            "data-contracts",
            "Data contracts and compatibility",
            "Production",
            "A data contract defines required fields, types, semantics, ownership, compatibility, quality thresholds, and change process.",
            "Use contracts across producers/consumers, schema evolution, streaming, and lakehouse tables.",
            "Producer -> versioned schema/contract -> Spark validation -> compatible consumer.",
            ("Version the schema.", "Treat required column removal/type changes as breaking.", "Publish ownership and rollback expectations."),
            '''contract = {
    "subject": "orders",
    "required": {"order_id": "long", "amount": "decimal"},
    "compatibility": "backward",
}
print(contract)''',
            "https://spark.apache.org/docs/latest/sql-data-sources-avro.html",
            "No external dependency for the contract example; production serialization may use Avro/Delta/Iceberg.",
        ),
        topic(
            "quality-gates",
            "Data-quality gates and quarantine",
            "Production",
            "Quality gates reject, quarantine, or report records that violate contract and business rules.",
            "Prevent corrupted data from being published while retaining evidence for repair.",
            "Input -> deterministic rules -> valid target + quarantine + metrics -> release gate.",
            ("Separate field, row, aggregate, and reconciliation checks.", "Version thresholds.", "Decide whether to fail, quarantine, or alert."),
            '''rules = {
    "valid_id": F.col("order_id").isNotNull(),
    "valid_amount": F.col("amount") >= 0,
}
valid = df.filter(rules["valid_id"] & rules["valid_amount"])
quarantine = df.filter(~(rules["valid_id"] & rules["valid_amount"]))''',
            "https://spark.apache.org/docs/latest/sql-ref-functions-builtin.html",
        ),
        topic(
            "idempotency-retries",
            "Idempotency, retries, and deterministic jobs",
            "Production",
            "Rerunning a bounded job should produce one logical result, not duplicates or inconsistent partial state.",
            "Build retries around batch IDs, source offsets, deterministic partitions, transactional tables, and exact output semantics.",
            "Retry key/batch ID -> source state -> atomic target operation -> commit marker.",
            ("Choose a stable natural or surrogate key.", "Replace/upsert or overwrite the exact partition.", "Commit source progress only after target success."),
            '''run_id = "orders-2026-12-07"
output = df.withColumn("_run_id", F.lit(run_id))
print("deterministic batch:", run_id)''',
            "https://spark.apache.org/docs/latest/structured-streaming-programming-guide.html#fault-tolerance-semantics",
        ),
        topic(
            "security-lineage",
            "Security, PII, lineage, and audit",
            "Production",
            "Data processing must carry identity, grants, encryption, classification, retention, lineage, and audit through every source, transformation, and sink.",
            "Design regulated or multi-tenant pipelines and avoid accidental cross-user/cross-environment exposure.",
            "Authorized user/job -> classified data -> least-privilege access -> catalog/audit/lineage.",
            ("Tag sensitive columns and datasets.", "Avoid broad driver logs.", "Use workload identities and catalog grants.", "Retain a redacted lineage event."),
            '''event = {
    "job": "orders-transform",
    "source": "redacted-source-reference",
    "target": "approved-target-reference",
    "run_id": "batch-104",
}
print(event)''',
            "https://spark.apache.org/docs/latest/security.html",
        ),
        topic(
            "cost-engineering",
            "Spark cost engineering",
            "Production",
            "Spark cost follows compute hours, storage, I/O, network, shuffle, retries, idle clusters, and managed-service premiums.",
            "Control cost while preserving SLOs using measured execution and storage evidence.",
            "Workload SLO -> partition/plan/runtime choices -> cluster utilization -> cost per outcome.",
            ("Measure job duration, bytes, retries, and cluster idle time.", "Autoscale/terminate.", "Avoid scanning broad history or collecting to driver."),
            '''cost_inputs = {
    "worker_hours": 6.0,
    "rate_per_hour": 1.2,
    "retries": 1,
    "estimated_compute": 6.0 * 1.2,
}
print(cost_inputs)''',
            "https://spark.apache.org/docs/latest/tuning.html",
            cautions="This is an educational cost model. Real cloud bills include platform, storage, network, software, and minimum-capacity charges.",
        ),
        topic(
            "incident-runbook",
            "PySpark incident investigation",
            "Operations",
            "An incident runbook correlates input, application/cluster, job/stage, executor, data quality, cloud access, and retry state.",
            "Investigate failed jobs, slow jobs, corrupt output, access denial, OOM, skew, and streaming lag.",
            "Alert -> correlation IDs -> source/application/cloud checks -> bounded diagnosis -> fix/reprocess/rollback.",
            ("Preserve logs and failing identifiers.", "Classify source, code, data, resource, network, identity, or platform failure.", "Reprocess only through idempotent paths."),
            '''runbook = [
    "Confirm time, application ID, batch/stream checkpoint",
    "Read root exception, not only executor noise",
    "Inspect slow stage and input volume",
    "Verify IAM/storage/catalog/network",
    "Validate output and choose safe retry/rollback",
]
print(runbook)''',
            "https://spark.apache.org/docs/latest/monitoring.html",
        ),
    ),
)


GROUPS = (
    FOUNDATIONS,
    DATAFRAME_SQL,
    ARCHITECTURE,
    STORAGE_FORMATS,
    STREAMING,
    ML,
    TESTING_OPS,
    AWS,
    AZURE,
    PLATFORMS,
    PRODUCTION,
)


class CatalogError(ValueError):
    pass


def validate_catalog(groups: tuple[Group, ...] = GROUPS) -> None:
    group_ids: set[str] = set()
    topic_ids: set[str] = set()
    for group in groups:
        if group.group_id in group_ids:
            raise CatalogError(f"Duplicate group id: {group.group_id}")
        group_ids.add(group.group_id)
        if not group.topics:
            raise CatalogError(f"Empty group: {group.group_id}")
        for item in group.topics:
            if item.topic_id in topic_ids:
                raise CatalogError(f"Duplicate topic id: {item.topic_id}")
            topic_ids.add(item.topic_id)
            if not all((
                item.title, item.group, item.concept, item.use_when,
                item.architecture, item.steps, item.example, item.source,
            )):
                raise CatalogError(f"Incomplete topic: {item.topic_id}")


def topic_map(groups: tuple[Group, ...] = GROUPS) -> dict[str, Topic]:
    return {
        item.topic_id: item
        for group in groups
        for item in group.topics
    }


def group_map(groups: tuple[Group, ...] = GROUPS) -> dict[str, Group]:
    return {group.group_id: group for group in groups}
