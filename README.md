# PySpark Engineering Manual

A modular, no-dependency manual runner for learning PySpark from fundamentals
through production AWS/Azure use.

## Start

Git Bash:

```bash
cd /c/Agents/pyspark
./run.sh
```

Ubuntu/WSL:

```bash
cd /mnt/c/Agents/pyspark
./runManually.py
./runManuallyUi.sh
# Permission-safe fallback:
bash ./runManuallyUi.sh
```

Or:

```bash
python runManually.py
```

PowerShell:

```powershell
cd C:\Agents\pyspark
python .\runManually.py
```

The runner itself does not install or execute Spark, AWS, Azure, Databricks,
Kafka, or database code. PySpark/cloud examples are displayed, copied, or
walked through safely. Run copied snippets only in a reviewed environment.

## Categories

The catalog covers:

1. Foundations
2. DataFrame and Spark SQL
3. Execution, memory, and performance
4. Storage, formats, and lakehouse
5. Structured Streaming
6. Spark ML and MLops
7. Testing, packaging, and operations
8. AWS and PySpark
9. Azure, Fabric, and Databricks
10. Platform choice
11. Production data engineering

It includes RDD/DataFrame boundaries, schemas, expressions, nulls, joins,
windows, UDF/Pandas UDF, Spark UI, jobs/stages/tasks, shuffle, AQE, skew,
Parquet/ORC, Delta Lake, Iceberg, small files, medallion architecture, CDC,
watermarks, checkpoints, state, MSK/Kinesis/Event Hubs, MLlib, MLflow, tests,
Spark Connect, EMR, Glue, S3, Lake Formation, Redshift, ADLS, Databricks,
Synapse, Fabric, IAM/Entra, secrets, observability, cost, and incident
runbooks.

## Interactive commands

At each menu:

- number: select a group or topic;
- `c`: copy the current code example;
- `w`: safe step-by-step walkthrough;
- `b`: Back;
- `0`: Exit.

Clipboard behavior:

- Windows: PowerShell clipboard;
- macOS/Linux: `pbcopy`, `wl-copy`, `xclip`, or `xsel`;
- if unavailable, the snippet is saved under the user's local cache.

## Direct commands

```bash
./run.sh --list
./run.sh --group foundations
./run.sh --topic spark-session
./run.sh --topic spark-session --copy
./run.sh --topic streaming-model --walkthrough
./run.sh --group aws --topic aws-s3
./run.sh --latest
```

Use `--list` to obtain every stable topic ID. Topic IDs remain usable in
scripts even if display labels change.

## Local manual UI

Browse the complete `pyspark_catalog.py` without a third-party package:

```bash
bash runManuallyUi.sh
```

Or invoke Python explicitly:

```bash
python runManuallyUi.py
python runManuallyUi.py --no-browser
```

PowerShell:

```powershell
python .\runManuallyUi.py --no-browser
```

The UI is display-only, bound to `127.0.0.1`, and provides search, group
filtering, complete topic details, snippet copying, Back, Home, and **Quit
server**. The **Latest Updates** button checks a bounded set of official
Apache Spark pages and shows `online`, `cached`, or `local` status with
checked-at time, why the result matters, and what to learn next. Network/TLS
failure falls back to the last successful metadata or local source
references; it never fabricates a release or feature. It never starts Spark
or runs copied code. Optional `--host` and
`--port` arguments control the local listener.

## Cloud interpretation

| Concern | AWS | Azure/Microsoft |
|---|---|---|
| Object storage | S3 | ADLS Gen2 / OneLake |
| Managed Spark | EMR, Glue, Databricks | Databricks, Synapse, Fabric |
| Catalog/governance | Glue Catalog/Lake Formation/Unity Catalog | Unity Catalog/Fabric governance |
| Streaming | MSK, Kinesis | Event Hubs |
| Identity | IAM roles | Entra managed identity/service principal |
| Secrets | Secrets Manager/KMS | Key Vault |
| Warehouse/analytics | Redshift/Athena | Fabric Warehouse/Synapse |

The cloud mappings are architectural equivalents, not identical services.
Exact connector, runtime, SQL, network, table-format, and IAM/RBAC behavior
depends on selected product versions. RepoForge/production use should therefore
ask for and record:

1. cloud provider and region;
2. Spark platform and runtime version;
3. Spark, Java, Python, and connector versions;
4. catalog and table format;
5. identity/secret mechanism;
6. source, checkpoint, and target paths;
7. read/write and cost boundaries.

Latest-update sources:

- `https://spark.apache.org/releases/`
- `https://spark.apache.org/docs/latest/`
- `https://spark.apache.org/docs/latest/api/python/`
- `https://spark.apache.org/docs/latest/spark-connect-overview.html`

Successful checks are cached in the current user's local cache directory.

## Requirements for running copied PySpark examples

- Python 3.10 or newer for this manual;
- a supported Java runtime for PySpark;
- a matching PySpark installation;
- any optional connector/package required by the platform;
- appropriate local or cloud resource permissions.

Examples intentionally use placeholders such as `DATA_BUCKET`, `STORAGE`, and
`approved_catalog`; they are not literal production values.

## Test

```bash
python -m unittest discover -s tests -v
```
